"""GALEX GR6/7 (MAST Catalogs 'Galex') within 10" of the star. Writes data/youth/galex_cone.csv, results/youth/galex.json."""
import json, warnings; warnings.filterwarnings("ignore")
from astroquery.mast import Catalogs
r = Catalogs.query_region("198.412502 -19.634674", radius="10 arcsec", catalog="Galex").to_pandas()
r.to_csv("data/youth/galex_cone.csv", index=False)
cols = [c for c in ["distance_arcmin","objid","nuv_mag","nuv_magerr","fuv_mag","fuv_magerr","nuv_exptime","fuv_exptime","nuv_artifact","fuv_artifact","survey"] if c in r.columns]
print(r[cols].to_string())
json.dump({"n": len(r), "rows": r[cols].to_dict("records")}, open("results/youth/galex.json","w"), indent=1, default=str)
