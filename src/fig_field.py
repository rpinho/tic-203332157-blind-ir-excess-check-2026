"""Figure: target vs matched-field controls (frozen 5 deg and post-outcome 17 deg) and C2 positives, in Ks-W3 / Ks-W4 excess."""
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
T = pd.read_csv("results/target_scored.csv").iloc[0]; F = pd.read_csv("results/field_controls.csv"); W = pd.read_csv("results/field_wide_controls.csv")
P = pd.read_csv("results/c2_positives.csv")
fig, ax = plt.subplots(1, 2, figsize=(11, 4.3))
for a, b in zip(ax, (3, 4)):
    det = W[np.isfinite(W[f"Sig{b}"])]
    a.hist(det[f"Sig{b}"], bins=np.arange(-6, 40, 0.5), color="0.6", label=f"wide controls, detected in W{b} ({len(det)}/{len(W)})")
    d5 = F[np.isfinite(F[f"Sig{b}"])]
    a.hist(d5[f"Sig{b}"], bins=np.arange(-6, 40, 0.5), color="tab:blue", alpha=.7, label=f"frozen 5-deg controls ({len(d5)}/{len(F)})")
    a.axvline(T[f"Sig{b}"], color="tab:red", lw=2, label=f"TIC 203332157 (Sig {T[f'Sig{b}']:.1f})")
    a.axvline(3, color="k", ls=":", lw=1)
    for s in P[f"Sig{b}"].replace(-np.inf, np.nan).dropna(): a.axvline(min(s, 39.5), color="tab:green", lw=.8, alpha=.6)
    a.set_xlabel(f"Sig{b} = excess in Ks-W{b} / sigma"); a.set_ylabel("stars"); a.set_yscale("log"); a.set_xlim(-6, 40)
    a.set_title(f"W{b} ({'12' if b == 3 else '22'} um); green = known warm disks (capped at 40)")
ax[0].legend(fontsize=7, loc="upper right")
plt.tight_layout(); plt.savefig("figures/field_controls.png", dpi=130)
