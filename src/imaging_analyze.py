"""FREEZE A1 (background-RMS test) and A2(ii) (flux-weighted centroids) on AllWISE Atlas images (data/imaging/).
Run: uv run -q --no-project --with astropy,numpy,scipy,certifi python -I src/imaging_analyze.py
Choices fixed here before looking at outputs: centroid aperture RADIUS 9" (W1, W3) / 15" (W4); background = median in a
50-70" annulus; iterate from the Gaia position at the WISE epoch until the shift < 0.01 pix (max 20); W1 is the reference.
sigma = 0.5*FWHM/SNR with FWHM 6.5" (W3) / 12" (W4) and SNR = AllWISE w3snr/w4snr (FREEZE). A1: robust RMS = 1.4826*MAD in a
1-3' annulus, vs the median over 20 random positions uniform within 0.5 deg (numpy seed 20261214)."""
import json, os, sys, math, urllib.request, urllib.parse, csv, io
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.stats import sigma_clipped_stats
from scipy.optimize import least_squares
import ssl, certifi
ssl._create_default_https_context = lambda: ssl.create_default_context(cafile=certifi.where())
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data/imaging"); OUT = os.path.join(ROOT, "results/imaging")
T = json.load(open(os.path.join(D, "targets.json")))
FWHM = {3: 6.5, 4: 12.0}; AP = {1: 9.0, 3: 9.0, 4: 15.0}; MINOFF = {3: 1.0, 4: 2.0}
def irsa(q):
    d = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}).encode()
    return list(csv.DictReader(io.StringIO(urllib.request.urlopen("https://irsa.ipac.caltech.edu/TAP/sync", d, timeout=180).read().decode())))
def mjd_to_year(m): return 2000.0 + (m - 51544.5) / 365.25
def propagate(g, year):
    dt = year - 2016.0; dec = float(g["dec"])
    return float(g["ra"]) + float(g["pmra"]) * dt / 3.6e6 / math.cos(math.radians(dec)), dec + float(g["pmdec"]) * dt / 3.6e6
def sep(a1, d1, a2, d2):  # arcsec, small-angle
    return 3600 * math.hypot((a1 - a2) * math.cos(math.radians(d2)), d1 - d2)
def offsets(a1, d1, a2, d2): return 3600 * (a1 - a2) * math.cos(math.radians(d2)), 3600 * (d1 - d2)
def load(path):
    h = fits.open(path)[0]; return np.asarray(h.data, float), WCS(h.header), h.header
def pixscale(w): return abs(w.wcs.cdelt[1]) * 3600 if w.wcs.has_cd() is False else abs(w.wcs.cd[1, 1]) * 3600
def centroid(img, w, ra0, dec0, rap):
    ps = pixscale(w); x, y = w.all_world2pix(ra0, dec0, 0); x, y = float(x), float(y)
    yy, xx = np.mgrid[:img.shape[0], :img.shape[1]]
    for it in range(20):
        r = np.hypot(xx - x, yy - y) * ps
        bg = np.nanmedian(img[(r >= 50) & (r <= 70)])
        m = (r <= rap) & np.isfinite(img); v = img[m] - bg
        nx, ny = (v * xx[m]).sum() / v.sum(), (v * yy[m]).sum() / v.sum()
        done = math.hypot(nx - x, ny - y) < 0.01; x, y = nx, ny
        if done: break
    ra, dec = w.all_pix2world(x, y, 0); return float(ra), float(dec), it + 1, float(v.sum())
def gaussfit(img, w, ra0, dec0, fwhm_guess):
    ps = pixscale(w); x0, y0 = [float(t) for t in w.all_world2pix(ra0, dec0, 0)]
    h = int(round(1.5 * fwhm_guess / ps)) + 2; xi, yi = int(round(x0)), int(round(y0))
    st = img[yi - h:yi + h + 1, xi - h:xi + h + 1]; yy, xx = np.mgrid[yi - h:yi + h + 1, xi - h:xi + h + 1]
    s0 = fwhm_guess / ps / 2.3548
    def res(p): A, X, Y, S, B = p; return (A * np.exp(-((xx - X) ** 2 + (yy - Y) ** 2) / (2 * S * S)) + B - st).ravel()
    p = least_squares(res, [np.nanmax(st) - np.nanmedian(st), x0, y0, s0, np.nanmedian(st)]).x
    ra, dec = w.all_pix2world(p[1], p[2], 0); return float(ra), float(dec), float(p[3] * ps * 2.3548)
def robust_rms(v):
    v = v[np.isfinite(v)]; return 1.4826 * np.median(np.abs(v - np.median(v)))
def annulus_stats(img, w, ra, dec, r1=60, r2=180):
    ps = pixscale(w); x, y = [float(t) for t in w.all_world2pix(ra, dec, 0)]
    h = int(r2 / ps) + 2; xi, yi = int(round(x)), int(round(y))
    if xi - h < 0 or yi - h < 0 or xi + h >= img.shape[1] or yi + h >= img.shape[0]: return None
    st = img[yi - h:yi + h + 1, xi - h:xi + h + 1]; yy, xx = np.mgrid[yi - h:yi + h + 1, xi - h:xi + h + 1]
    r = np.hypot(xx - x, yy - y) * ps; v = st[(r >= r1) & (r <= r2)]
    _, _, sc = sigma_clipped_stats(v, sigma=3); return robust_rms(v), float(sc)
gaia = {}
for name in T:
    if name == "TIC203332157":
        g = irsa("SELECT source_id,ra,dec,pmra,pmdec,parallax,phot_g_mean_mag FROM gaia_dr3_source WHERE source_id=3507313007364356608")[0]
    else:
        sid = {"HephD": "2660349163149053824", "HephE": "3190232820489766656", "HephG": "2644370304260053376"}[name]
        g = irsa(f"SELECT source_id,ra,dec,pmra,pmdec,parallax,phot_g_mean_mag FROM gaia_dr3_source WHERE source_id={sid}")[0]
    gaia[name] = g
RES = {}
for name in T:
    g = gaia[name]; ra0, dec0 = float(g["ra"]), float(g["dec"])
    aw = irsa("SELECT designation,ra,dec,w1snr,w3snr,w4snr,w1mpro,w3mpro,w4mpro,w1mjdmean,w3mjdmean,w4mjdmean FROM allwise_p3as_psd WHERE "
              f"CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra0},{dec0},{6/3600}))=1")
    aw = sorted(aw, key=lambda r: sep(float(r["ra"]), float(r["dec"]), ra0, dec0))[0]
    ep = {b: mjd_to_year(float(aw[f"w{b}mjdmean"])) for b in (1, 3, 4)}
    R = {"gaia": g, "allwise": aw, "epochs_yr": ep, "bands": {}}
    star = {b: propagate(g, ep[b]) for b in (1, 3, 4)}
    R["star_at_epoch"] = {b: star[b] for b in star}
    cen = {}
    for b in (1, 3, 4):
        img, w, hdr = load(os.path.join(D, f"{name}_allwise_w{b}.fits"))
        ra, dec, nit, flux = centroid(img, w, *star[b], AP[b])
        gra, gdec, gfw = gaussfit(img, w, *star[b], {1: 8.4, 3: 9.0, 4: 16.0}[b])
        cen[b] = (ra, dec)
        R["bands"][b] = {"fw_centroid": [ra, dec], "iterations": nit, "fw_off_from_star_epoch_arcsec": sep(ra, dec, *star[b]),
                         "fw_off_EN_from_star": offsets(ra, dec, *star[b]),
                         "gauss_centroid": [gra, gdec], "gauss_fwhm_arcsec": gfw, "gauss_off_from_star_epoch_arcsec": sep(gra, gdec, *star[b]),
                         "catalog_off_from_star_arcsec": sep(float(aw["ra"]), float(aw["dec"]), *star[b])}
    for b in (3, 4):
        snr = float(aw[f"w{b}snr"]) if aw[f"w{b}snr"] else float("nan")
        sig = 0.5 * FWHM[b] / snr; thr = max(3 * sig, MINOFF[b])
        off = sep(*cen[b], *cen[1]); goff = sep(*R["bands"][b]["gauss_centroid"], *R["bands"][1]["gauss_centroid"])
        R["bands"][b].update({"snr": snr, "sigma_arcsec": sig, "threshold_arcsec": thr, "offset_vs_W1_arcsec": off,
                              "offset_EN_vs_W1": offsets(*cen[b], *cen[1]), "gauss_offset_vs_W1_arcsec": goff,
                              "BLEND_SUSPECT": bool(off > thr), "BLEND_SUSPECT_gauss_secondary": bool(goff > thr)})
    if name == "TIC203332157":  # A1 background-RMS test on full tiles
        rng = np.random.default_rng(20261214); n = 20
        rr = 0.5 * np.sqrt(rng.random(n)); th = 2 * np.pi * rng.random(n)
        pos = [(ra0 + r * math.cos(t) / math.cos(math.radians(dec0)), dec0 + r * math.sin(t)) for r, t in zip(rr, th)]
        R["A1"] = {"random_positions": pos}
        for b in (3, 4):
            img, w, hdr = load(os.path.join(D, f"{name}_allwise_w{b}_tile.fits"))
            t_mad, t_clip = annulus_stats(img, w, *star[b])
            ctrl = [annulus_stats(img, w, a, d) for a, d in pos]; ctrl = [c for c in ctrl if c]
            med_mad = float(np.median([c[0] for c in ctrl])); med_clip = float(np.median([c[1] for c in ctrl]))
            # point source at the W1 position: peak S/N of the bg-subtracted image within 3" of W1 centroid vs annulus RMS
            x, y = [float(t) for t in w.all_world2pix(*cen[1], 0)]; ps = pixscale(w)
            yy, xx = np.mgrid[int(y) - 10:int(y) + 11, int(x) - 10:int(x) + 11]; st = img[int(y) - 10:int(y) + 11, int(x) - 10:int(x) + 11]
            rad = np.hypot(xx - x, yy - y) * ps
            bgv = np.nanmedian(img[int(y) - 60:int(y) + 61, int(x) - 60:int(x) + 61])
            peak = float(np.nanmax(st[rad <= 3]) - bgv)
            R["A1"][f"W{b}"] = {"target_rms_mad": float(t_mad), "target_rms_clipstd": t_clip, "field_median_rms_mad": med_mad,
                                "field_median_rms_clipstd": med_clip, "ratio_mad": float(t_mad / med_mad), "ratio_clipstd": t_clip / med_clip,
                                "n_controls": len(ctrl), "peak_within_3arcsec_of_W1_over_rms": peak / t_mad,
                                "structured": bool(t_mad / med_mad > 2), "point_source_at_W1": bool(peak / t_mad > 5)}
    RES[name] = R
json.dump(RES, open(os.path.join(OUT, "centroids_A1.json"), "w"), indent=1, default=str)
for name, R in RES.items():
    print(name, {b: (round(R["bands"][b]["offset_vs_W1_arcsec"], 2), round(R["bands"][b]["threshold_arcsec"], 2), R["bands"][b]["BLEND_SUSPECT"],
                     round(R["bands"][b]["gauss_offset_vs_W1_arcsec"], 2)) for b in (3, 4)})
    print("  off from star:", {b: round(R["bands"][b]["fw_off_from_star_epoch_arcsec"], 2) for b in (1, 3, 4)})
    if "A1" in R: print("  A1:", {k: v for k, v in R["A1"].items() if k != "random_positions"})
