"""Gaia DR3 TAP with fallback: ESA archive, then ARI Heidelberg mirror. Logs which one answered."""
import json, os, pyvo
URLS = ["https://gea.esac.esa.int/tap-server/tap", "https://gaia.ari.uni-heidelberg.de/tap"]
def query(adql, log="results/services.json"):
    err = []
    for u in URLS:
        try:
            r = pyvo.dal.TAPService(u).run_sync(adql, maxrec=2_000_000).to_table().to_pandas()
            d = json.load(open(log)) if os.path.exists(log) else {}
            d.setdefault("gaia_tap", []); d["gaia_tap"].append(u) if u not in d["gaia_tap"] else None
            json.dump(d, open(log, "w"), indent=1)
            return r
        except Exception as e:
            err.append(f"{u}: {str(e)[:200]}")
    raise RuntimeError("; ".join(err))
