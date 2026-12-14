"""Gaia DR3 NSS (VizieR I/357, CfA mirror; ESA archive down, ARI mirror 500 on 2026-12-14): 5" cone in every NSS table.
A wide control cone shows each table answers. Writes results/youth/nss_vizier.json."""
import json, urllib.parse, urllib.request
M = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?"
T = ["tboasb1c","tboeb","tboes","tbooc","tbooac","tbooavc","tbootsc","tbootsvc","tbosb1","tbosb1c","tbosb2","tbosb2c","acc7","acc9","linspec1"]
out = {}
for t in T:
    q = urllib.parse.urlencode({"-source": f"I/357/{t}", "-c": "198.412502 -19.634674", "-c.rs": 5, "-out": "Source"})
    rows = [l for l in urllib.request.urlopen(M + q, timeout=120).read().decode().splitlines() if l.strip() and not l.startswith("#")]
    out[t] = rows[3:]
json.dump(out, open("results/youth/nss_vizier.json", "w"), indent=1); print(out)
