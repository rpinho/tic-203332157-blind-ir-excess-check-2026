"""Fetch imaging for FREEZE A1/A2 (imaging worker). Downloads go to data/imaging/. Logs services to results/imaging/services_imaging.json.
Targets: TIC 203332157 (full AllWISE Atlas tiles W1-W4 for the A1 background test) and Hephaistos D, E, G (cutouts)."""
import csv, io, json, os, sys, tarfile, time, urllib.request, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data/imaging"); os.makedirs(D, exist_ok=True)
LOG = os.path.join(ROOT, "results/imaging/services_imaging.json"); os.makedirs(os.path.dirname(LOG), exist_ok=True)
log = json.load(open(LOG)) if os.path.exists(LOG) else {}
def get(url, out, timeout=600):
    if os.path.exists(out) and os.path.getsize(out) > 0: return out
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "open-science-client"})
            with urllib.request.urlopen(req, timeout=timeout) as r, open(out + ".part", "wb") as f:
                f.write(r.read())
            os.replace(out + ".part", out); return out
        except Exception as e:
            print("retry", url, e, file=sys.stderr); time.sleep(5 * (i + 1))
    raise RuntimeError(url)
TARGETS = {"TIC203332157": (198.412502, -19.634674)}
for row in csv.DictReader(open("data/hephaistos_contardo_candidates.csv")):
    if row["source"] == "Suazo2024" and row["label"] in ("D", "E", "G"):
        TARGETS["Heph" + row["label"]] = (float(row["ra_deg"]), float(row["dec_deg"]))
json.dump(TARGETS, open(os.path.join(D, "targets.json"), "w"), indent=1)
IBE = "https://irsa.ipac.caltech.edu/ibe"
for name, (ra, dec) in TARGETS.items():
    q = urllib.request.urlopen(f"{IBE}/search/wise/allwise/p3am_cdd?POS={ra},{dec}&ct=csv", timeout=120).read().decode()
    rows = list(csv.DictReader(io.StringIO(q)))
    # pick the tile whose centre is closest
    import math
    rows.sort(key=lambda r: (float(r["crval1"]) - ra) ** 2 * math.cos(math.radians(dec)) ** 2 + (float(r["crval2"]) - dec) ** 2)
    cid = rows[0]["coadd_id"]; ddir = f"{cid[:2]}/{cid[:4]}/{cid}"
    for b in (1, 2, 3, 4):
        base = f"{IBE}/data/wise/allwise/p3am_cdd/{ddir}/{cid}-w{b}-int-3.fits"
        if name == "TIC203332157":
            get(base, os.path.join(D, f"{name}_allwise_w{b}_tile.fits"))
        else:
            get(base + f"?center={ra},{dec}&size=400arcsec&gzip=false", os.path.join(D, f"{name}_allwise_w{b}.fits"))
        if name == "TIC203332157":
            get(base + f"?center={ra},{dec}&size=400arcsec&gzip=false", os.path.join(D, f"{name}_allwise_w{b}.fits"))
    log.setdefault("allwise_atlas_ibe", {})[name] = cid
    # unWISE (allwise-era coadds, W1-W4) cutout, 2.75"/pix, 120 px
    out = os.path.join(D, f"{name}_unwise.tgz")
    try:
        get(f"http://unwise.me/cutout_fits?version=allwise&ra={ra}&dec={dec}&size=120&bands=1234&file_img_m=on&file_invvar_m=on&file_std_m=on&file_n_m=on", out)
        with tarfile.open(out) as t:
            for m in t.getmembers():
                if m.isfile() and m.name.endswith(".fits") or m.name.endswith(".fits.gz"):
                    m.name = os.path.basename(m.name); t.extract(m, os.path.join(D, f"{name}_unwise"))
        log["unwise_cutout"] = "http://unwise.me/cutout_fits?version=allwise"
    except Exception as e:
        log.setdefault("failures", []).append(f"unwise {name}: {e}")
    # Legacy Surveys DR10 cutouts (jpg grz, fits grz) 60" at 0.262"/pix
    for layer in ("ls-dr10",):
        try:
            get(f"https://www.legacysurvey.org/viewer/jpeg-cutout?ra={ra}&dec={dec}&layer={layer}&pixscale=0.262&size=240", os.path.join(D, f"{name}_ls_grz.jpg"))
            get(f"https://www.legacysurvey.org/viewer/fits-cutout?ra={ra}&dec={dec}&layer={layer}&pixscale=0.262&size=240&bands=grz", os.path.join(D, f"{name}_ls_grz.fits"))
            log["legacy_cutout"] = "https://www.legacysurvey.org/viewer (layer ls-dr10)"
        except Exception as e:
            log.setdefault("failures", []).append(f"legacy cutout {name}: {e}")
    json.dump(log, open(LOG, "w"), indent=1)
print(json.dumps(log, indent=1))
