"""W1/W2 near-IR colour check for the BINARY_IR rule: field AllWISE stars within 4 deg with J-Ks within 0.05 of the target
(0.777), 2MASS-like quality (ph_qual 'AA' in W1/W2, cc_flags '00' first two, ext_flg 0, 8.5 < W1 < 11). Compare target Ks-W1,
W1-W2 with the field median and robust scatter. Writes data/youth/w12_field.csv, results/youth/w12_field.json."""
import json, sys, numpy as np, pandas as pd
sys.path.insert(0, "src"); from irsa import query
try: f = pd.read_csv("data/youth/w12_field.csv")
except FileNotFoundError:
    f = query("""SELECT ra, dec, j_m_2mass, h_m_2mass, k_m_2mass, w1mpro, w1sigmpro, w2mpro, w2sigmpro, ph_qual, cc_flags FROM allwise_p3as_psd
      WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',198.412502,-19.634674,4))=1 AND w1mpro BETWEEN 8.5 AND 11 AND ext_flg = 0
      AND j_m_2mass - k_m_2mass BETWEEN 0.727 AND 0.827""", async_=True)
    f.to_csv("data/youth/w12_field.csv", index=False)
f = f[(f.ph_qual.str[:2] == "AA") & (f.cc_flags.str[:2] == "00")]
f = f.assign(kw1=f.k_m_2mass - f.w1mpro, w12=f.w1mpro - f.w2mpro)
T = dict(kw1=9.842-9.785, w12=9.785-9.767, ekw1=np.hypot(0.022, 0.022), ew12=np.hypot(0.022, 0.021))
out = {"n_field": int(len(f))}
for c in ("kw1", "w12"):
    m = float(f[c].median()); s = float(1.4826*np.median(np.abs(f[c]-m)))
    out[c] = dict(target=round(T[c], 3), field_median=round(m, 3), field_robust_scatter=round(s, 3),
                  sigma=round((T[c]-m)/np.hypot(s, T["e"+c]), 2), percentile=round(float((f[c] < T[c]).mean()*100), 1))
json.dump(out, open("results/youth/w12_field.json", "w"), indent=1); print(json.dumps(out, indent=1))
