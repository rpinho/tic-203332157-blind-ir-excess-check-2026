"""X-ray / UV cone searches through the VizieR CfA mirror (asu-tsv; CDS VizieR returned 404 on 2026-12-14).
2RXS (Boller+2016 J/A+A/588/A103/cat2rxs), RASS BSC (IX/10A/1rxs) and FSC (IX/29/rass_fsc), eRASS1 Main (Merloni+2024,
J/A+A/682/A34/erass1-m). Wide (10') cone too, to show the catalog returns rows here (coverage sanity).
Writes data/youth/xray_<cat>_<radius>.tsv and results/youth/xray_query.json."""
import json, urllib.parse, urllib.request
RA, DEC = 198.412502, -19.634674
M = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?"
cats = {"2RXS": "J/A+A/588/A103/cat2rxs", "RASS_BSC": "IX/10A/1rxs", "RASS_FSC": "IX/29/rass_fsc", "eRASS1_main": "J/A+A/682/A34/erass1-m"}
out = {"mirror": M}
for k, cat in cats.items():
    for rad in (60, 600):
        q = urllib.parse.urlencode({"-source": cat, "-c": f"{RA} {DEC}", "-c.rs": rad, "-out.all": "", "-out.add": "_r", "-sort": "_r", "-out.max": 200})
        try:
            txt = urllib.request.urlopen(M + q, timeout=180).read().decode()
            rows = [l for l in txt.splitlines() if l and not l.startswith("#")]
            # header, units, dashes then data
            data = rows[3:] if len(rows) >= 3 else []
            open(f"data/youth/xray_{k}_{rad}.tsv", "w").write(txt)
            nearest = data[0].split("\t")[0] if data else None
            out[f"{k}_{rad}arcsec"] = {"n": len(data), "nearest_r_arcmin": nearest, "header": rows[0][:300] if rows else None}
        except Exception as e:
            out[f"{k}_{rad}arcsec"] = {"error": str(e)[:200]}
json.dump(out, open("results/youth/xray_query.json", "w"), indent=1); print(json.dumps(out, indent=1))
