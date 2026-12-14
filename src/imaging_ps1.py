"""FREEZE A2(i) cross-check: PS1 DR2 stack (primaryDetection=1) within 12" of each target, with PSF-Kron (r, i) as a
star/galaxy indicator (i_PSF - i_Kron > 0.05 -> extended). Writes results/imaging/ps1_stack.json."""
import csv, io, json, math, os, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(os.path.join(ROOT, "data/imaging/targets.json"))); OUT = {}
cols = "[objID,raMean,decMean,nDetections,primaryDetection,gPSFMag,rPSFMag,iPSFMag,zPSFMag,yPSFMag,rKronMag,iKronMag,iinfoFlag,iinfoFlag2]"
for name, (ra, dec) in T.items():
    u = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/stack.csv?" + urllib.parse.urlencode(
        {"ra": ra, "dec": dec, "radius": 12 / 3600, "primaryDetection": 1, "columns": cols})
    rows = list(csv.DictReader(io.StringIO(urllib.request.urlopen(u, timeout=180).read().decode())))
    for r in rows:
        r["sep_arcsec"] = round(3600 * math.hypot((float(r["raMean"]) - ra) * math.cos(math.radians(dec)), float(r["decMean"]) - dec), 2)
        try: r["i_psf_minus_kron"] = round(float(r["iPSFMag"]) - float(r["iKronMag"]), 3) if float(r["iPSFMag"]) > 0 and float(r["iKronMag"]) > 0 else None
        except Exception: r["i_psf_minus_kron"] = None
    OUT[name] = sorted(rows, key=lambda r: r["sep_arcsec"])
json.dump(OUT, open(os.path.join(ROOT, "results/imaging/ps1_stack.json"), "w"), indent=1)
for n, rows in OUT.items():
    print(n)
    for r in rows: print("  ", r["sep_arcsec"], r["nDetections"], *(r[k] for k in ("gPSFMag", "rPSFMag", "iPSFMag", "zPSFMag", "iKronMag")), r["i_psf_minus_kron"])
