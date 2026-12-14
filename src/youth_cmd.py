"""CMD test (FREEZE A3 pre-main-sequence: > 0.5 mag above the MS with ruwe < 1.4 and no NSS solution).
Field: IRSA gaia_dr3_source, parallax > 10 mas, parallax_over_error > 20, ruwe < 1.4, |b| > 20, 1.2 < bp_rp < 2.0,
first 6000 by random_index. MS = running median M_G in 0.05-mag colour bins (dwarfs within 1 mag of a first-pass median),
local MS at the target's BP-RP by linear interpolation; robust scatter 1.4826*MAD. Height above MS = MS(bp_rp) - M_G(target)
(positive = brighter). Reported with no extinction (star at 105 pc, b = +43; SFD-level reddening tiny) and with GSP-Phot A_G=0.34,
E(BP-RP)=A_G/1.89 (approx. ratio for K stars) for completeness. Writes data/youth/cmd_field.csv, results/youth/cmd.json,
figures/youth_cmd.png."""
import json, sys, numpy as np, pandas as pd
sys.path.insert(0, "src"); from irsa import query
try: f = pd.read_csv("data/youth/cmd_field.csv")
except FileNotFoundError:
    f = query("""SELECT TOP 6000 source_id, phot_g_mean_mag, bp_rp, parallax, ruwe, b FROM gaia_dr3_source
      WHERE parallax > 10 AND parallax_over_error > 20 AND ruwe < 1.4 AND ABS(b) > 20 AND bp_rp BETWEEN 1.2 AND 2.0
      AND phot_g_mean_mag IS NOT NULL ORDER BY random_index""", async_=True)
    f.to_csv("data/youth/cmd_field.csv", index=False)
f["MG"] = f.phot_g_mean_mag + 5*np.log10(f.parallax/100)
G, BR, PLX = 12.506217956542969, 1.5865249633789062, 9.4853
MG_t = G + 5*np.log10(PLX/100)
def runmed(d, bins):
    c = 0.5*(bins[1:]+bins[:-1]); m = []; s = []
    for lo, hi in zip(bins[:-1], bins[1:]):
        x = d.MG[(d.bp_rp >= lo) & (d.bp_rp < hi)]
        m.append(np.median(x) if len(x) >= 10 else np.nan); s.append(1.4826*np.median(np.abs(x-np.median(x))) if len(x) >= 10 else np.nan)
    return c, np.array(m), np.array(s)
bins = np.arange(1.2, 2.0001, 0.05)
c0, m0, _ = runmed(f, bins)
dw = f[np.abs(f.MG - np.interp(f.bp_rp, c0, m0)) < 1.0]
c, m, s = runmed(dw, bins)
out = {"n_field": int(len(f)), "n_dwarfs": int(len(dw)), "MG_target": round(float(MG_t), 3), "bp_rp_target": round(BR, 4)}
for lab, ag in (("no_extinction", 0.0), ("gspphot_AG_0.34", 0.34)):
    br = BR - ag/1.89; mg = MG_t - ag
    ms = float(np.interp(br, c, m)); sc = float(np.interp(br, c, s))
    out[lab] = {"bp_rp": round(br, 3), "M_G": round(mg, 3), "MS_median_M_G": round(ms, 3), "MS_robust_scatter": round(sc, 3),
                "height_above_MS_mag": round(ms - mg, 3), "PMS_flag(>0.5)": bool(ms - mg > 0.5)}
json.dump(out, open("results/youth/cmd.json", "w"), indent=1); print(json.dumps(out, indent=1))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(5, 6))
ax.plot(f.bp_rp, f.MG, ".", ms=1.5, color="0.7", label=f"Gaia DR3 field, plx>10 mas (N={len(f)})")
ax.plot(c, m, "b-", label="dwarf running median"); ax.plot(c, m-0.5, "b:", label="median - 0.5 mag (PMS line)")
ax.plot(BR, MG_t, "r*", ms=14, label="TIC 203332157")
ax.invert_yaxis(); ax.set_xlabel("BP-RP"); ax.set_ylabel("M_G"); ax.legend(fontsize=7); ax.set_xlim(1.2, 2.0); ax.set_ylim(10.5, 4.5)
fig.tight_layout(); fig.savefig("figures/youth_cmd.png", dpi=130)
