"""FREEZE A2(i) with Legacy Surveys DR10 Tractor (Data Lab TAP, pulled by src/legacy_retry.py). Fluxes in nanomaggies (AB 22.5).
Measured excess = AllWISE flux (Vega->AB: W3 +5.174, W4 +6.620) minus a photosphere from the frozen locus colour (Ks - W_b locus at
the star's BP-RP; filled in from results/target_scored.csv when present, else Ks-W3 = 0.10, Ks-W4 = 0.15 placeholders, stated)."""
import numpy as np, pandas as pd, json, os
t = pd.read_csv("data/legacy_dr10_tractor_12as.csv")
ra0, de0 = 198.4125020371675, -19.63467361360816      # the star's Tractor position (Gaia ref, epoch 2016)
t["sep"] = np.hypot((t.ra - ra0) * 3600 * np.cos(np.radians(de0)), (t.dec - de0) * 3600)
for b in (1, 2, 3, 4): t[f"snr_w{b}"] = t[f"flux_w{b}"] * np.sqrt(t[f"flux_ivar_w{b}"])
t["rmag"] = 22.5 - 2.5 * np.log10(t.flux_r.clip(lower=1e-6))
star = t.ref_id.astype(str).str.contains("3507313007364356608")
Ks = 9.842; AW = {3: 8.291, 4: 6.360}; AB = {3: 5.174, 4: 6.620}
loc = {3: 0.10, 4: 0.15}; src = "placeholder"
if os.path.exists("results/target_scored.csv"):
    s = pd.read_csv("results/target_scored.csv").iloc[0]
    loc = {b: (Ks - AW[b]) - s[f"E{b}"] for b in (3, 4)}; src = "frozen locus"
out = {"photosphere_source": src, "sources": t[["ls_id", "type", "sep", "rmag", "flux_w1", "snr_w1", "flux_w3", "snr_w3", "flux_w4", "snr_w4",
       "shape_r"]].round(3).to_dict("records")}
for b in (3, 4):
    f_aw = 10 ** ((22.5 - (AW[b] + AB[b])) / 2.5); f_ph = 10 ** ((22.5 - (Ks - loc[b] + AB[b])) / 2.5); exc = f_aw - f_ph
    o = t[~star & (t.sep <= (6 if b == 3 else 12))]
    o12 = t[~star & (t.sep <= 12)]
    signed = o12[f"flux_w{b}"].sum(); pos = o12[f"flux_w{b}"].clip(lower=0).sum()
    nonpsf = o[(o.type != "PSF") & (o[f"snr_w{b}"] >= 3)]
    out[f"W{b}"] = {"allwise_flux": f_aw, "photosphere_flux": f_ph, "measured_excess": exc,
        "tractor_star_flux": float(t.loc[star, f"flux_w{b}"].iloc[0]), "tractor_star_snr": float(t.loc[star, f"snr_w{b}"].iloc[0]),
        "others_within12_signed": signed, "others_within12_positive_only": pos,
        "frac_signed": signed / exc, "frac_positive_only": pos / exc,
        "rule_i_signed": bool(signed / exc >= 0.5), "rule_i_positive_only": bool(pos / exc >= 0.5),
        "rule_ii_nonpsf_ge3": nonpsf.ls_id.tolist()}
json.dump(out, open("results/legacy_blend.json", "w"), indent=1, default=float)
print(t[["ls_id", "type", "sep", "rmag", "flux_w1", "snr_w1", "flux_w2", "snr_w2", "flux_w3", "snr_w3", "flux_w4", "snr_w4", "maskbits", "wisemask_w1"]].round(2).sort_values("sep").to_string())
print(json.dumps({k: v for k, v in out.items() if k != "sources"}, indent=1, default=float))
