"""AMENDMENT A5 (post-outcome): the frozen matched field (max 5 deg) holds far fewer than 500 matched dwarfs, so p >= 1/(N+1) > 0.01
and the frozen excess rule cannot be met by any star. Same matching (|dG|<=0.5, |dBP-RP|<=0.15, dwarf, poe>=5, AllWISE BN < 3",
2MASS Ks), radius grown 10, 15, 20, 25, 30 deg until >= 500. AllWISE/2MASS attached per star by small cones (3 threads)."""
import sys, os, json; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from irsa import query, cone_wise_2mass, attach
from excess import sig, lum_class
ms = pd.read_csv("results/ms_median.csv")
T = pd.read_csv("results/target_scored.csv").iloc[0]
G0, C0, ra, dec, SID = T.phot_g_mean_mag, T.bp_rp, T.ra, T.dec, int(T.source_id)
for r in (10, 15, 20, 25, 30):
    g = query(f"""SELECT g.source_id, g.ra, g.dec, g.parallax, g.parallax_over_error, g.phot_g_mean_mag, g.bp_rp, g.ruwe, g.pmra, g.pmdec,
      ap.ag_gspphot, x.original_ext_source_id, x.angular_distance FROM gaia_dr3_source g
      JOIN gaia_dr3_allwise_best_neighbour x ON g.source_id = x.source_id
      LEFT JOIN gaia_dr3_astrophys_param ap ON g.source_id = ap.source_id
      WHERE CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',{ra},{dec},{r}))=1 AND g.phot_g_mean_mag BETWEEN {G0-0.5} AND {G0+0.5}
      AND g.bp_rp BETWEEN {C0-0.15} AND {C0+0.15} AND g.parallax_over_error >= 5 AND g.source_id <> {SID} AND x.angular_distance < 3""", async_=True)
    g["MG"] = g.phot_g_mean_mag + 5 * np.log10(g.parallax / 100); g["cls"] = lum_class(g.MG, g.bp_rp, ms)
    g = g[g.cls == "dwarf"]; print(f"r={r}: {len(g)} matched dwarfs with AllWISE BN", flush=True)
    if len(g) >= 560: break      # margin for stars that lose 2MASS Ks
os.makedirs("data/field_wide", exist_ok=True)
def one(i):
    f = f"data/field_wide/{int(g.source_id.iloc[i])}.csv"
    if os.path.exists(f): return pd.read_csv(f)
    w = attach(g.iloc[[i]], cone_wise_2mass(g.ra.iloc[i], g.dec.iloc[i], 0.003, 0, 20)); w.to_csv(f, index=False); return w
with ThreadPoolExecutor(3) as ex: W = pd.concat(list(ex.map(one, range(len(g)))))
W = W[W.k_m.notna()]
W["sep_deg"] = np.degrees(np.arccos(np.clip(np.sin(np.radians(dec))*np.sin(np.radians(W.dec)) + np.cos(np.radians(dec))*np.cos(np.radians(W.dec))*np.cos(np.radians(W.ra-ra)), -1, 1)))
W = W.sort_values("sep_deg").head(500)   # nearest 500 with WISE + Ks (all, if fewer)
W = sig(W, ag_col="ag_gspphot"); W.to_csv("results/field_wide_controls.csv", index=False)
out = {"amendment": "A5 post-outcome", "radius_queried_deg": r, "N": int(len(W)), "max_sep_deg": float(W.sep_deg.max())}
for b in (3, 4):
    s = W[f"Sig{b}"].values; st = float(T[f"Sig{b}"]); k = int((s >= st).sum())
    fin = s[np.isfinite(s)]
    out[f"W{b}"] = {"Sig_target": st, "n_ctrl_ge": k, "p": (1 + k) / (len(s) + 1), "excess_rule": bool(st >= 3 and (1 + k) / (len(s) + 1) < 0.01),
        "ctrl_rate_sig_ge3": float((s >= 3).mean()), "ctrl_detected_frac": float(np.isfinite(s).mean()),
        "ctrl_sig_quantiles_detected": {q: float(np.quantile(fin, q)) for q in (0.5, 0.9, 0.99, 1.0)} if len(fin) else None,
        "C1_null_valid": bool((s >= 3).mean() <= 0.02), "ctrl_ids_sig_ge3": W.loc[s >= 3, "source_id"].astype(str).tolist()}
json.dump(out, open("results/field_wide_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
