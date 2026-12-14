"""eROSITA-DE (erosita.mpe.mpg.de eRODat APIs): cone search DR1_Main/DR2_Main within 60", and upper limits at the star
(band 024 = 0.2-2.3 keV) for DR1 eRASS1 and DR2 eRASS:3. Writes data/youth/erosita_*.json/.xml and results/youth/erosita.json."""
import json, urllib.request
RA, DEC = 198.412502, -19.634674
B = "https://erosita.mpe.mpg.de/erodat/"
out = {}
for cat in ["DR1_Main", "DR2_Main"]:
    u = f"{B}catalogue/SCS?CAT={cat}&RA={RA}&DEC={DEC}&SR={60/3600:.6f}&VERB=1"
    try:
        x = urllib.request.urlopen(u, timeout=120).read().decode(); open(f"data/youth/erosita_{cat}_60.xml", "w").write(x)
        out[cat + "_60arcsec_rows"] = x.count("<TR>")
    except Exception as e: out[cat] = "error " + str(e)[:150]
for dr, band in [("DR1_eRASS1", "024"), ("DR2_eRASSc3", "024"), ("DR2_eRASSc3", "023")]:
    u = f"{B}upperlimit/service?ra={RA}&dec={DEC}&band={band}&dr_survey={dr}"
    try:
        j = json.loads(urllib.request.urlopen(u, timeout=120).read()); out[f"UL_{dr}_{band}"] = j
    except Exception as e: out[f"UL_{dr}_{band}"] = "error " + str(e)[:150]
json.dump(out, open("results/youth/erosita.json", "w"), indent=1); print(json.dumps(out, indent=1))
