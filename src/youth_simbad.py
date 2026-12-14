"""SIMBAD: object type, IDs, bibliography (CDS then CfA mirror). Writes data/youth/simbad_*.csv."""
import json, sys, pyvo
URLS = ["https://simbad.cds.unistra.fr/simbad/sim-tap", "https://simbad.cfa.harvard.edu/simbad/sim-tap"]
RA, DEC = 198.412502, -19.634674
q_obj = f"""SELECT TOP 5 b.oid, b.main_id, b.otype, b.sp_type, b.ra, b.dec, DISTANCE(POINT('ICRS',b.ra,b.dec),POINT('ICRS',{RA},{DEC}))*3600 AS sep
FROM basic b WHERE CONTAINS(POINT('ICRS',b.ra,b.dec), CIRCLE('ICRS',{RA},{DEC},0.0042))=1 ORDER BY sep"""
for u in URLS:
    try:
        s = pyvo.dal.TAPService(u)
        obj = s.run_sync(q_obj).to_table().to_pandas(); used = u; break
    except Exception as e:
        print("FAIL", u, str(e)[:200])
else:
    sys.exit("all SIMBAD mirrors failed")
print(used); print(obj.to_string())
obj.to_csv("data/youth/simbad_cone.csv", index=False)
if len(obj):
    oid = int(obj.oid[0])
    ids = s.run_sync(f"SELECT id FROM ident WHERE oidref={oid}").to_table().to_pandas()
    ot = s.run_sync(f"SELECT otype FROM otypes WHERE oidref={oid}").to_table().to_pandas()
    bib = s.run_sync(f'SELECT r.bibcode, r.title, r."year" FROM has_ref h JOIN ref r ON h.oidbibref=r.oidbib WHERE h.oidref={oid}').to_table().to_pandas()
    ids.to_csv("data/youth/simbad_ids.csv", index=False); bib.to_csv("data/youth/simbad_bib.csv", index=False); ot.to_csv("data/youth/simbad_otypes.csv", index=False)
    print(ids.to_string()); print(ot.to_string()); print(bib.to_string())
d = json.load(open("results/services.json")); d["simbad_tap"] = used; json.dump(d, open("results/services.json","w"), indent=1)
