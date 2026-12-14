"""Fetch PS1 DR2 stack cutouts (g, r, i FITS, 60") as the optical panel while Legacy Surveys DR10 is down (DEPARTURE)."""
import csv, io, json, os, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "data/imaging")
T = json.load(open(os.path.join(D, "targets.json")))
for name, (ra, dec) in T.items():
    t = urllib.request.urlopen("https://ps1images.stsci.edu/cgi-bin/ps1filenames.py?" + urllib.parse.urlencode({"ra": ra, "dec": dec, "filters": "gri"}), timeout=120).read().decode()
    for r in csv.DictReader(io.StringIO(t), delimiter=" "):
        out = os.path.join(D, f"{name}_ps1_{r['filter']}.fits")
        if os.path.exists(out): continue
        u = "https://ps1images.stsci.edu/cgi-bin/fitscut.cgi?" + urllib.parse.urlencode({"ra": ra, "dec": dec, "size": 240, "format": "fits", "red": r["filename"]})
        open(out, "wb").write(urllib.request.urlopen(u, timeout=300).read())
        print(out)
