"""Gaia DR3 NSS tables for the target (ESA archive, then ARI Heidelberg mirror via src/gaiatap.py). Writes results/youth/nss.json."""
import json, sys; sys.path.insert(0, "src"); from gaiatap import query
SID = 3507313007364356608; out = {}
for t in ["nss_two_body_orbit", "nss_acceleration_astro", "nss_non_linear_spectro", "nss_vim_fl"]:
    try: out[t] = int(len(query(f"SELECT source_id FROM gaiadr3.{t} WHERE source_id = {SID}")))
    except Exception as e: out[t] = "error: " + str(e)[:300]
json.dump(out, open("results/youth/nss.json", "w"), indent=1); print(out)
