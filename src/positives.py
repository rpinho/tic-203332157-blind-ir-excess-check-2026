"""C2: known warm-dust positives through the same all-sky locus and Sig rule (Sig >= 3 in W3 or W4). AU Mic reported, not counted."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd, pyvo
from irsa import query, cone_wise_2mass, attach
from excess import sig, lum_class
NAMES = {"BD+20 307": "BD+20 307", "HD 23514": "HD 23514", "HD 15407A": "HD 15407A", "HD 145263": "HD 145263",
         "HD 113766A": "HD 113766A", "HD 166191": "HD 166191", "ID8": "2MASS J08090250-4858172", "V488 Per": "V* V488 Per",
         "EF Cha": "V* EF Cha", "TWA 7": "TWA 7", "AU Mic (weak, not counted)": "V* AU Mic"}
sim = pyvo.dal.TAPService("https://simbad.cfa.harvard.edu/simbad/sim-tap")
rows = []
for k, n in NAMES.items():
    r = sim.run_sync(f"""SELECT i2.id AS gid FROM ident i JOIN ident i2 ON i2.oidref = i.oidref
        WHERE i.id = '{n}' AND i2.id LIKE 'Gaia DR3 %'""").to_table()
    if len(r) == 0:  # SIMBAD pads identifiers; retry through the name resolver form
        r = sim.run_sync(f"""SELECT i2.id AS gid FROM ident i JOIN ident i2 ON i2.oidref = i.oidref
            WHERE i.id = '{n.replace(" ", "  ", 1)}' AND i2.id LIKE 'Gaia DR3 %'""").to_table()
    gid = int(str(r["gid"][0]).split()[-1]) if len(r) else None
    print(k, gid, flush=True); rows.append((k, gid))
P = pd.DataFrame(rows, columns=["name", "source_id"]); P.to_csv("data/positives_ids.csv", index=False)
ids = ",".join(str(int(x)) for x in P.source_id.dropna())
g = query(f"""SELECT g.source_id, g.ra, g.dec, g.parallax, g.phot_g_mean_mag, g.bp_rp, g.ruwe, g.pmra, g.pmdec, ap.ag_gspphot,
   x.original_ext_source_id, x.angular_distance FROM gaia_dr3_source g
   LEFT JOIN gaia_dr3_allwise_best_neighbour x ON g.source_id = x.source_id
   LEFT JOIN gaia_dr3_astrophys_param ap ON g.source_id = ap.source_id WHERE g.source_id IN ({ids})""")
import pandas as _pd
m = _pd.concat([attach(g.iloc[[i]], cone_wise_2mass(g.ra.iloc[i], g.dec.iloc[i], 0.01, -5, 20)) for i in range(len(g))]).merge(P, on="source_id", how="right")
ms = pd.read_csv("results/ms_median.csv")
m["MG"] = m.phot_g_mean_mag + 5 * np.log10(m.parallax / 100)
m["cls"] = lum_class(m.MG, m.bp_rp, ms)
m.loc[m.cls == "other", "cls"] = "dwarf"   # pre-MS young positives sit above the MS; the dwarf locus is the relevant photosphere
m = sig(m, ag_col="ag_gspphot")
m["flag"] = (m.Sig3 >= 3) | (m.Sig4 >= 3)
cols = ["name", "source_id", "bp_rp", "k_m", "tq", "w3mpro", "w4mpro", "wq", "cc_flags", "E3", "Sig3", "E4", "Sig4", "out3", "out4", "flag"]
m[cols].to_csv("results/c2_positives.csv", index=False); print(m[cols].to_string())
cnt = m[~m.name.str.startswith("AU Mic")]
have = cnt[cnt.k_m.notna() & cnt.w3mpro.notna()]
print(f"C2: flagged {int(have.flag.sum())}/{len(have)} with data (dropped {len(cnt)-len(have)}); pass needs >= 80%:",
      "PASS" if have.flag.mean() >= 0.8 else "FAIL")
