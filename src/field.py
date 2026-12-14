"""Matched-field calibration (FREEZE): Gaia DR3 stars with |dG|<=0.5, |d(BP-RP)|<=0.15, same luminosity class, poe>=5, in a cone that
grows 1.0 -> 5.0 deg in 0.5 steps until >= 500 have an AllWISE best neighbour within 3" and 2MASS Ks. Target scored the same way.
p_b = (1 + #{Sig_b(ctrl) >= Sig_b(target)}) / (N + 1). Also C1: Sig_b >= 3 rate among controls (<= 2% to validate)."""
import sys, os, json; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
from irsa import query, cone_wise_2mass, attach
from excess import sig, lum_class
SID = 3507313007364356608
ms = pd.read_csv("results/ms_median.csv")
def gaia(where):
    return query(f"""SELECT g.source_id, g.ra, g.dec, g.parallax, g.parallax_over_error, g.phot_g_mean_mag, g.bp_rp, g.ruwe, g.pmra, g.pmdec, ap.ag_gspphot,
      x.original_ext_source_id, x.angular_distance FROM gaia_dr3_source g
      LEFT JOIN gaia_dr3_allwise_best_neighbour x ON g.source_id = x.source_id
      LEFT JOIN gaia_dr3_astrophys_param ap ON g.source_id = ap.source_id WHERE {where}""", async_=True)
def prep(g):
    g = g.copy(); g["MG"] = g.phot_g_mean_mag + 5 * np.log10(g.parallax / 100)
    g["cls"] = lum_class(g.MG, g.bp_rp, ms); return g
T = prep(gaia(f"g.source_id = {SID}")); T = attach(T, cone_wise_2mass(T.ra[0], T.dec[0], 0.01, 0, 20)); T = sig(T, ag_col="ag_gspphot")
t = T.iloc[0]; print("target class", t.cls, "E3 %.3f Sig3 %.2f E4 %.3f Sig4 %.2f out3 %s out4 %s" % (t.E3, t.Sig3, t.E4, t.Sig4, t.out3, t.out4))
G0, C0, ra, dec = t.phot_g_mean_mag, t.bp_rp, t.ra, t.dec
for r in np.arange(1.0, 5.01, 0.5):
    g = gaia(f"""CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',{ra},{dec},{r}))=1 AND g.phot_g_mean_mag BETWEEN {G0-0.5} AND {G0+0.5}
      AND g.bp_rp BETWEEN {C0-0.15} AND {C0+0.15} AND g.parallax_over_error >= 5 AND g.source_id <> {SID}""")
    g = prep(g); g = g[(g.cls == t.cls) & (g.angular_distance < 3)]
    n_ok = len(g)
    if n_ok == 0: continue
    # Ks window: target Ks 9.84; matched |dG|<=0.5, |dBP-RP|<=0.15 dwarfs lie well within 8.5-11.2 (checked on the G-Ks spread below)
    W = attach(g, cone_wise_2mass(ra, dec, r, 8.5, 11.2)); W = W[W.k_m.notna()]
    print('  G-Ks range of matched', float((W.phot_g_mean_mag-W.k_m).min()), float((W.phot_g_mean_mag-W.k_m).max()))
    print(f"r={r} candidates {n_ok} with WISE+Ks {len(W)}", flush=True)
    if len(W) >= 500: break
W = sig(W, ag_col="ag_gspphot"); W["radius_deg"] = r
W.to_csv("results/field_controls.csv", index=False); T.to_csv("results/target_scored.csv", index=False)
out = {"radius_deg": float(r), "N": int(len(W)), "target": {"cls": t.cls, "bp_rp": float(C0), "G": float(G0)}}
for b in (3, 4):
    s = W[f"Sig{b}"].values; st = float(t[f"Sig{b}"])
    k = int((s >= st).sum()); p = (1 + k) / (len(s) + 1)
    out[f"W{b}"] = {"E": float(t[f"E{b}"]), "Sig": st, "n_ctrl_ge": k, "p": p, "excess_rule": bool(st >= 3 and p < 0.01),
                    "bonferroni_0.005": bool(st >= 3 and p < 0.005), "ctrl_rate_sig_ge3": float((s >= 3).mean()),
                    "ctrl_detected_frac": float(np.isfinite(s).mean()), "ctrl_max_sig": float(np.max(s[np.isfinite(s)])) if np.isfinite(s).any() else None,
                    "C1_null_valid": bool((s >= 3).mean() <= 0.02)}
json.dump(out, open("results/field_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
