"""FREEZE primary statistic. E_b = (Ks - W_b) - Locus_b(bp_rp); Sig_b = E_b / sqrt(sKs^2 + sWb^2 + s_b^2). Detected only if the AllWISE
ph_qual character for the band is A or B; otherwise Sig = -inf (upper limit, never an excess). De-reddening of Ks-W_b when ag > 0.1
with A_Ks/A_G = 0.078, A_W3/A_G = 0.056, A_W4/A_G = 0.028 (A_W - ratios as frozen)."""
import numpy as np, pandas as pd
RAT = {"k": 0.078, 3: 0.056, 4: 0.028}
def load_locus(cls, b, root="results"):
    return pd.read_csv(f"{root}/locus_{cls}_w{b}.csv")
def locus_at(L, x):
    x = np.asarray(x, float)
    med = np.interp(x, L.xmean, L["median"]); sc = np.interp(x, L.xmean, L.scatter)
    out = (x < L.lo.min()) | (x > L.hi.max())
    return med, sc, out
def lum_class(mg, bp_rp, ms):
    m = np.interp(bp_rp, ms.bp_rp, ms.MG_median)
    return np.where(np.abs(mg - m) <= 1.0, "dwarf", np.where(mg < m - 2, "giant", "other"))
def sig(df, cls_col="cls", ag_col=None, root="results"):
    df = df.copy()
    for b in (3, 4):
        df[f"E{b}"] = np.nan; df[f"Sig{b}"] = -np.inf; df[f"out{b}"] = True
        for cls in ("dwarf", "giant"):
            m = (df[cls_col] == cls).values
            if not m.any(): continue
            L = load_locus(cls, b, root)
            med, sc, out = locus_at(L, df.loc[m, "bp_rp"])
            col = (df.loc[m, "k_m"] - df.loc[m, f"w{b}mpro"]).values
            if ag_col is not None:
                ag = df.loc[m, ag_col].fillna(0).values
                col = col - np.where(ag > 0.1, ag * (RAT["k"] - RAT[b]), 0)
            E = col - med
            s = np.sqrt(df.loc[m, "k_cmsig"].values**2 + df.loc[m, f"w{b}sigmpro"].values**2 + sc**2)
            det = df.loc[m, "wq"].astype(str).str[b-1].isin(["A", "B"]).values & np.isfinite(E) & np.isfinite(s)
            S = np.where(det, E / s, -np.inf)
            df.loc[m, f"E{b}"] = E; df.loc[m, f"Sig{b}"] = S; df.loc[m, f"out{b}"] = out
    return df
