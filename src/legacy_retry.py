"""Retry the FREEZE A2(i) Legacy Surveys DR10 Tractor pull (12" box) via NOIRLab Data Lab TAP, then the viewer cat.json."""
import time, sys, json, urllib.request, pyvo, pandas as pd
Q = """SELECT ls_id, ra, dec, type, brick_primary, flux_g, flux_r, flux_z, flux_ivar_r, flux_w1, flux_ivar_w1, flux_w2, flux_ivar_w2,
 flux_w3, flux_ivar_w3, flux_w4, flux_ivar_w4, shape_r, ref_cat, ref_id, pmra, pmdec, ref_epoch, maskbits, fitbits, wisemask_w1
 FROM ls_dr10.tractor WHERE ra BETWEEN 198.4125-0.0036 AND 198.4125+0.0036 AND dec BETWEEN -19.6347-0.0034 AND -19.6347+0.0034"""
for i in range(24):
    try:
        r = pyvo.dal.TAPService("https://datalab.noirlab.edu/tap").run_sync(Q).to_table().to_pandas()
        r.to_csv("data/legacy_dr10_tractor_12as.csv", index=False); print("OK datalab", len(r), flush=True); sys.exit(0)
    except Exception as e: print(i, "datalab", str(e)[:80], flush=True)
    try:
        u = "https://www.legacysurvey.org/viewer/ls-dr10/cat.json?ralo=198.4089&rahi=198.4161&declo=-19.6381&dechi=-19.6313"
        d = json.load(urllib.request.urlopen(u, timeout=60)); json.dump(d, open("data/legacy_dr10_viewer_cat.json", "w"))
        print("OK viewer", flush=True); sys.exit(0)
    except Exception as e: print(i, "viewer", str(e)[:80], flush=True)
    time.sleep(600)
sys.exit(1)
