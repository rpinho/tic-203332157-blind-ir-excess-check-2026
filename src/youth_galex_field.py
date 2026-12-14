"""NUV excess vs field K dwarfs: Gaia DR3 (IRSA) stars within 3 deg with |d(BP-RP)| <= 0.15, parallax > 3 mas, ruwe < 1.4,
G 11-14.5; each matched to MAST GALEX (Catalogs 'Galex') within 3". Compare NUV - G of the target with the field distribution
(target NUV = 21.82 +/- 0.09 from the deepest GALEX visit, 0.8" match). Writes data/youth/galex_field.csv, results/youth/galex_field.json."""
import json, sys, warnings, numpy as np, pandas as pd; warnings.filterwarnings("ignore")
sys.path.insert(0, "src"); from irsa import query
from astroquery.mast import Catalogs
RA, DEC, BR, G, NUV = 198.412502, -19.634674, 1.5865, 12.506, 21.821
try: f = pd.read_csv("data/youth/galex_field.csv")
except FileNotFoundError:
    f = query(f"""SELECT TOP 80 source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax FROM gaia_dr3_source WHERE
      CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},3))=1 AND bp_rp BETWEEN {BR-0.15} AND {BR+0.15} AND parallax > 3
      AND ruwe < 1.4 AND phot_g_mean_mag BETWEEN 11 AND 14.5 AND source_id != 3507313007364356608 ORDER BY random_index""")
    nuv = []
    for r in f.itertuples():
        try:
            g = Catalogs.query_region(f"{r.ra} {r.dec}", radius="3 arcsec", catalog="Galex").to_pandas()
            g = g[g.nuv_mag.notna()].sort_values("nuv_exptime", ascending=False)
            nuv.append((g.nuv_mag.iloc[0], g.nuv_magerr.iloc[0], g.nuv_exptime.iloc[0]) if len(g) else (np.nan, np.nan, np.nan))
        except Exception: nuv.append((np.nan, np.nan, np.nan))
    f[["nuv_mag", "nuv_magerr", "nuv_exptime"]] = nuv
    f.to_csv("data/youth/galex_field.csv", index=False)
d = f.dropna(subset=["nuv_mag"]); d = d.assign(nuvg=d.nuv_mag - d.phot_g_mean_mag)
# linear trend of NUV-G with BP-RP among field stars, residual of the target
k = np.polyfit(d.bp_rp, d.nuvg, 1); res = d.nuvg - np.polyval(k, d.bp_rp); t_res = (NUV - G) - np.polyval(k, BR)
sc = 1.4826*np.median(np.abs(res - np.median(res)))
out = {"n_field_queried": int(len(f)), "n_field_with_NUV": int(len(d)), "target_NUV_minus_G": round(NUV-G, 3),
       "field_NUV_minus_G_median": round(float(d.nuvg.median()), 3), "field_NUV_minus_G_p05_p95": [round(float(x),3) for x in d.nuvg.quantile([.05,.95])],
       "target_residual_vs_field_trend": round(float(t_res), 3), "field_residual_robust_scatter": round(float(sc), 3),
       "target_percentile_bluer_than": round(float((res < t_res).mean()*100), 1),
       "note": "negative residual = NUV excess (activity). Faint field stars without a GALEX detection are missing, which biases the field toward bluer NUV-G."}
json.dump(out, open("results/youth/galex_field.json", "w"), indent=1); print(json.dumps(out, indent=1))
