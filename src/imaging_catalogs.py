"""Catalog side of FREEZE A1/A2(iii)/A2(iv): AllWISE neighbourhood (W1<6 within 1'), CatWISE/unWISE positions,
SEIP/AKARI/IRAS/Herschel point sources, CAOM coverage (Spitzer/Herschel/AKARI images), radio (NVSS/FIRST/VLASS/RACS),
PS1 DR2 within 12". Writes results/imaging/catalogs_<name>.json."""
import json, os, sys, time, urllib.request, urllib.parse, io, csv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results/imaging"); os.makedirs(OUT, exist_ok=True)
T = json.load(open(os.path.join(ROOT, "data/imaging/targets.json")))
SVC = {}
def http(url, data=None, timeout=180):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "open-science-client"})
    return urllib.request.urlopen(req, timeout=timeout).read().decode()
def tap(base, q, timeout=180):
    d = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}).encode()
    txt = http(base + "/sync", d, timeout)
    if txt.lstrip().startswith("<"): raise RuntimeError(txt[:400])
    return list(csv.DictReader(io.StringIO(txt)))
IRSA = "https://irsa.ipac.caltech.edu/TAP"
def cone(tab, cols, ra, dec, r_arcsec, ra_c="ra", dec_c="dec"):
    q = (f"SELECT {cols} FROM {tab} "
         f"WHERE CONTAINS(POINT('ICRS',{ra_c},{dec_c}),CIRCLE('ICRS',{ra},{dec},{r_arcsec/3600}))=1")
    rows = tap(IRSA, q)
    import math
    for r in rows:  # separation computed locally (IRSA's DISTANCE()*3600 raised ORA-01722)
        try:
            a, b = float(r[ra_c]), float(r[dec_c])
            r["sep_arcsec"] = round(3600 * math.degrees(math.acos(min(1, math.sin(math.radians(b)) * math.sin(math.radians(dec)) + math.cos(math.radians(b)) * math.cos(math.radians(dec)) * math.cos(math.radians(a - ra))))), 2)
        except Exception: pass
    return rows
def safe(key, fn):
    try: return fn()
    except Exception as e:
        SVC.setdefault("failures", []).append(f"{key}: {str(e)[:200]}"); return f"FAILED: {str(e)[:200]}"
names = sys.argv[1:] or list(T)
for name in names:
    ra, dec = T[name]; R = {"ra": ra, "dec": dec}
    full = name == "TIC203332157"
    R["allwise_60"] = safe("allwise", lambda: cone("allwise_p3as_psd", "designation,ra,dec,w1mpro,w2mpro,w3mpro,w4mpro,w3snr,w4snr,cc_flags,ext_flg,nb,na,w1sat,w3sat,w4sat,w3flg,w4flg,moon_lev,ph_qual", ra, dec, 60))
    R["catwise_12"] = safe("catwise", lambda: cone("catwise_2020", "source_name,ra,dec,w1mpro,w2mpro,pmra,pmdec,meanobsmjd", ra, dec, 12))
    R["unwise_12"] = safe("unwise", lambda: cone("unwise_2019", "unwise_objid,ra,dec,flux_w1,flux_w2", ra, dec, 12))
    if full:
        R["seip_30"] = safe("seip", lambda: cone("slphotdr4", "objid,ra,dec,i1_f_ap1,i1_df_ap1,i2_f_ap1,i3_f_ap1,i4_f_ap1,m1_f_psf,m1_df_psf", ra, dec, 30))
        R["akari_irc_30"] = safe("akari_irc", lambda: cone("akari_irc", "*", ra, dec, 30))
        R["akari_fis_60"] = safe("akari_fis", lambda: cone("akari_fis", "*", ra, dec, 60))
        R["iraspsc_120"] = safe("iraspsc", lambda: cone("iraspsc", "*", ra, dec, 120))
        R["irasfsc_120"] = safe("irasfsc", lambda: cone("irasfsc", "*", ra, dec, 120))
        for t in ("ppsc_70", "ppsc_100", "ppsc_160", "spsc250"):
            R[t + "_30"] = safe(t, lambda: cone(t, "*", ra, dec, 30))
        R["hppsc2_bl_30"] = safe("hppsc2", lambda: cone("hppsc2_bl", "*", ra, dec, 30))
        # Image coverage in IRSA CAOM (Spitzer, Herschel, AKARI ...)
        R["caom_coverage"] = safe("caom", lambda: tap(IRSA,
            "SELECT o.collection, o.instrument_name, p.energy_bandpassname, COUNT(*) AS n FROM caom.plane p JOIN caom.observation o ON p.obsid=o.obsid "
            f"WHERE CONTAINS(POINT('ICRS',{ra},{dec}), p.poly)=1 GROUP BY o.collection, o.instrument_name, p.energy_bandpassname"))
    # PS1 DR2 mean object (MAST)
    def ps1():
        u = ("https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv?" + urllib.parse.urlencode(
            {"ra": ra, "dec": dec, "radius": 12 / 3600, "nDetections.gte": 1, "columns": "[objID,raMean,decMean,nDetections,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,yMeanPSFMag,iMeanKronMag,epochMean,qualityFlag,objInfoFlag]"}))
        rows = list(csv.DictReader(io.StringIO(http(u))))
        SVC["ps1"] = "catalogs.mast.stsci.edu panstarrs dr2 mean"; return rows
    R["ps1_12"] = safe("ps1", ps1)
    # Radio: VizieR cone (NVSS VIII/65, FIRST VIII/92/first14, VLASS J/ApJS/255/30 (CIRADA QL ep1), RACS-low J/other/PASA/38.58)
    def viz(cat, r=10):
        for host in ("https://vizier.cds.unistra.fr", "https://vizier.cfa.harvard.edu"):
            try:
                u = f"{host}/viz-bin/asu-tsv?" + urllib.parse.urlencode({"-source": cat, "-c": f"{ra} {dec}", "-c.rs": r, "-out.max": 50, "-out.add": "_r", "-out.all": ""})
                txt = http(u, timeout=90)
                lines = [l for l in txt.splitlines() if l and not l.startswith("#")]
                SVC.setdefault("vizier", set()).add(host)
                return lines
            except Exception as e:
                last = e
        raise last
    R["radio"] = {}
    for key, cat in (("NVSS", "VIII/65/nvss"), ("FIRST", "VIII/92/first14"), ("VLASS_QL_ep1", "J/ApJS/255/30/comp"), ("RACS_low", "J/other/PASA/38.58/gausscut"), ("RACS_low_cat2", "VIII/112")):
        R["radio"][key] = safe(key, lambda: viz(cat))
    json.dump(R, open(os.path.join(OUT, f"catalogs_{name}.json"), "w"), indent=1, default=str)
    print(name, "done")
SVC = {k: (sorted(v) if isinstance(v, set) else v) for k, v in SVC.items()}
json.dump(SVC, open(os.path.join(OUT, "services_catalogs.json"), "w"), indent=1)
print(json.dumps(SVC, indent=1))
