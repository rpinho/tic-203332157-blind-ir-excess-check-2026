"""FREEZE reference locus: all-sky Gaia DR3 x AllWISE x 2MASS, plx>5, poe>20, ruwe<1.2, |b|>20, 2MASS AAA, cc_flags 0000, ext_flg 0,
5.5<=Ks<=9.0; first 20,000 by random_index; dwarfs |M_G - median(bp_rp)| <= 1. Writes data/locus_sample.csv, results/locus.csv."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
from irsa import query
def cone_list(n=300, seed=20261214):
    from astropy.coordinates import SkyCoord
    rng = np.random.default_rng(seed); out = []
    while len(out) < n:
        ra = rng.uniform(0, 360); dec = np.degrees(np.arcsin(rng.uniform(-1, 1)))
        if abs(SkyCoord(ra, dec, unit="deg").galactic.b.deg) <= 25: continue   # cone edge stays at |b| > 20
        out.append((ra, dec))
    return out
def fetch_cone(i, ra, dec):
    from irsa import cone_wise_2mass, attach
    f = f"data/locus_cones/cone_{i:03d}.csv"
    if os.path.exists(f): return
    g = query(f"""SELECT g.source_id, g.random_index, g.ra, g.dec, g.l, g.b, g.parallax, g.phot_g_mean_mag, g.bp_rp, g.ruwe, g.pmra, g.pmdec,
      g.parallax_over_error, x.original_ext_source_id, x.angular_distance
      FROM gaia_dr3_source g JOIN gaia_dr3_allwise_best_neighbour x ON g.source_id = x.source_id
      WHERE CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',{ra},{dec},5))=1 AND g.parallax > 5 AND g.parallax_over_error > 20
      AND g.ruwe < 1.2 AND x.angular_distance < 3""")
    g = g[g.b.abs() > 20]
    m = attach(g, cone_wise_2mass(ra, dec, 5, 5.5, 9.0))
    m = m[(m.cc_flags == "0000") & (m.ext_flg == 0) & (m.tq == "AAA") & (m.k_m >= 5.5) & (m.k_m <= 9.0)].copy()
    m["cone"] = i; m.to_csv(f + ".tmp", index=False); os.replace(f + ".tmp", f)
    print(f"cone {i} ra={ra:.1f} dec={dec:.1f} gaia {len(g)} pass {len(m)}", flush=True)
# AMENDMENT A1: random_index is not indexed on IRSA; sample = seeded random 5-deg cones at |b| > 20 deg, dedup by source_id in
# cone order, first 20,000 passing rows. Shards (argv: shard k of 3) fetch cones in parallel; assembly is in cone order.
os.makedirs("data/locus_cones", exist_ok=True)
CONES = cone_list()
if len(sys.argv) > 1 and sys.argv[1] != "assemble":
    k, n = map(int, sys.argv[1].split("/"))
    for i, (ra, dec) in enumerate(CONES):
        if i % n == k: fetch_cone(i, ra, dec)
        if i % n == k and i > 0:
            done = [f for f in os.listdir("data/locus_cones") if f.endswith(".csv")]
            ids = sorted(int(f[5:8]) for f in done)
            # stop once the contiguous prefix of cones already holds > 20,000 rows after dedup
            pref = []
            for j in range(len(CONES)):
                if j not in ids: break
                pref.append(j)
            if pref and sum(len(pd.read_csv(f"data/locus_cones/cone_{j:03d}.csv")) for j in pref) > 32000: break
    sys.exit(0)
if not os.path.exists("data/locus_raw.csv"):
    parts = []; seen = set()
    for i in range(len(CONES)):
        f = f"data/locus_cones/cone_{i:03d}.csv"
        if not os.path.exists(f): break
        p = pd.read_csv(f); p = p[~p.source_id.isin(seen)]; seen.update(p.source_id); parts.append(p)
    raw = pd.concat(parts); assert len(raw) >= 20000, f"only {len(raw)} rows in the contiguous cone prefix"
    raw.head(20000).to_csv("data/locus_raw.csv", index=False)
d = pd.read_csv("data/locus_raw.csv").head(20000).copy()
d["MG"] = d.phot_g_mean_mag + 5 * np.log10(d.parallax / 100)
def running_median(x, y, w=0.1):
    ok = np.isfinite(x) & np.isfinite(y); xa, ya = x, y; x, y = x[ok], y[ok]
    bins = np.arange(np.floor(x.min()*10)/10, x.max() + w, w)
    idx = np.digitize(x, bins); med = pd.Series(y).groupby(idx).median()
    cen = np.array([(bins[i-1] + w/2) for i in med.index])
    return np.where(np.isfinite(xa), np.interp(xa, cen, med.values), np.nan), (cen, med.values)
d["MG_ms"], ms = running_median(d.bp_rp.values, d.MG.values)
d["dwarf"] = (d.MG - d.MG_ms).abs() <= 1.0
d["giant"] = d.MG < d.MG_ms - 2
d.to_csv("data/locus_sample.csv", index=False)
pd.DataFrame({"bp_rp": ms[0], "MG_median": ms[1]}).to_csv("results/ms_median.csv", index=False)
def locus(sub, band, minn=50):
    sub = sub[sub[f"w{band}snr"] >= 10]
    c = (sub.k_m - sub[f"w{band}mpro"]).values; x = sub.bp_rp.values
    edges = list(np.arange(np.floor(x.min()*10)/10, x.max() + 0.1, 0.1)); rows = []; i = 0
    while i < len(edges) - 1:
        j = i + 1
        while j < len(edges) - 1 and ((x >= edges[i]) & (x < edges[j])).sum() < minn: j += 1
        m = (x >= edges[i]) & (x < edges[j])
        if m.sum() >= minn:
            med = np.median(c[m]); rows.append((edges[i], edges[j], x[m].mean(), med, 1.4826*np.median(np.abs(c[m]-med)), m.sum()))
        i = j
    return pd.DataFrame(rows, columns=["lo", "hi", "xmean", "median", "scatter", "n"])
for cls in ["dwarf", "giant"]:
    for b in (3, 4):
        L = locus(d[d[cls]], b); L.to_csv(f"results/locus_{cls}_w{b}.csv", index=False)
print(len(d), d.dwarf.sum(), d.giant.sum())
for b in (3, 4):
    L = pd.read_csv(f"results/locus_dwarf_w{b}.csv"); print(f"W{b}", L[(L.lo <= 1.9) & (L.hi >= 1.3)].to_string())
