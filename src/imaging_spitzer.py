"""FREEZE A2(iii): Spitzer SEIP mosaics (AOR 10895872, 2005-07-12, PID 67xx) covering TIC 203332157.
Aperture photometry (IRAC r=3.6" bg 3.6-8.4", apcorr 1.125/1.120/1.135/1.221 (IRAC handbook table 4.7, 3/3-7 px));
MIPS24 r=7" bg 20-32" apcorr 1.61 (MIPS handbook)), flux-weighted centroid in the aperture, 2D-Gaussian centroid, and
every local peak >5 sigma within 12" of the star.
Run: uv run -q --no-project --with astropy,numpy,scipy,certifi python -I src/imaging_spitzer.py"""
import json, os, math
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.wcs.utils import proj_plane_pixel_scales
from scipy.ndimage import maximum_filter
from scipy.optimize import least_squares
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "data/imaging")
g = {"ra": 198.412502, "dec": -19.634674, "pmra": 81.03, "pmdec": -40.83}  # Gaia DR3 (WORKER_BRIEF / data/target_gaia.csv)
EP = 2000.0 + (53567.26 - 51544.5) / 365.25
ra_s = g["ra"] + g["pmra"] * (EP - 2016) / 3.6e6 / math.cos(math.radians(g["dec"])); dec_s = g["dec"] + g["pmdec"] * (EP - 2016) / 3.6e6
BANDS = {"IRAC1": ("IRAC.1", 3.6, (3.6, 8.4), 1.125, 1.66), "IRAC2": ("IRAC.2", 3.6, (3.6, 8.4), 1.120, 1.72),
         "IRAC3": ("IRAC.3", 3.6, (3.6, 8.4), 1.135, 1.88), "IRAC4": ("IRAC.4", 3.6, (3.6, 8.4), 1.221, 1.98),
         "MIPS24": ("MIPS.1", 7.0, (20, 32), 1.61, 6.0)}
OUT = {"epoch_yr": EP, "star_at_epoch": [ra_s, dec_s], "bands": {}}
for b, (f, rap, (r1, r2), apc, fwhm) in BANDS.items():
    h = fits.open(os.path.join(D, f"seip_{f}.mosaic.fits"))[0]; img = h.data.astype(float); w = WCS(h.header)
    cov = fits.open(os.path.join(D, f"seip_{f}.cov.fits"))[0].data
    ps = proj_plane_pixel_scales(w)[1] * 3600
    x, y = [float(t) for t in w.all_world2pix(ra_s, dec_s, 0)]
    if not (0 <= x < img.shape[1] and 0 <= y < img.shape[0]):
        OUT["bands"][b] = "outside mosaic"; continue
    c = float(cov[int(round(y)), int(round(x))])
    if not (c > 0 and np.isfinite(img[int(round(y)), int(round(x))])):
        OUT["bands"][b] = "no coverage at the star (cov=0/NaN; star off this channel's field of view)"; continue
    yy, xx = np.mgrid[:img.shape[0], :img.shape[1]]
    hw = int(40 / ps); sl = (slice(max(0, int(y) - hw), int(y) + hw), slice(max(0, int(x) - hw), int(x) + hw))
    I, X, Y = img[sl], xx[sl], yy[sl]
    r = np.hypot(X - x, Y - y) * ps
    ann = I[(r >= r1) & (r <= r2) & np.isfinite(I)]
    bg = np.median(ann); rms = 1.4826 * np.median(np.abs(ann - bg))
    m = (r <= rap) & np.isfinite(I); v = I[m] - bg
    pix_sr = (ps / 206264.806) ** 2
    flux_mjy = v.sum() * pix_sr * 1e9 * apc; err_mjy = rms * math.sqrt(m.sum()) * pix_sr * 1e9 * apc
    cx, cy = (v * X[m]).sum() / v.sum(), (v * Y[m]).sum() / v.sum()
    cra, cdec = [float(t) for t in w.all_pix2world(cx, cy, 0)]
    off = 3600 * math.hypot((cra - ra_s) * math.cos(math.radians(dec_s)), cdec - dec_s)
    # Gaussian fit
    s0 = fwhm / ps / 2.3548; hh = int(2 * fwhm / ps) + 2; xi, yi = int(round(x)), int(round(y))
    st = img[yi - hh:yi + hh + 1, xi - hh:xi + hh + 1]; gy, gx = np.mgrid[yi - hh:yi + hh + 1, xi - hh:xi + hh + 1]
    ok = np.isfinite(st)
    def res(p): A, X0, Y0, S, B = p; return (A * np.exp(-((gx - X0) ** 2 + (gy - Y0) ** 2) / (2 * S * S)) + B - st)[ok]
    p = least_squares(res, [np.nanmax(st) - bg, x, y, s0, bg]).x
    gra, gdec = [float(t) for t in w.all_pix2world(p[1], p[2], 0)]
    goff = 3600 * math.hypot((gra - ra_s) * math.cos(math.radians(dec_s)), gdec - dec_s)
    # peaks within 12"
    Ib = np.where(np.isfinite(I), I - bg, -np.inf)
    pk = (Ib == maximum_filter(Ib, size=max(3, int(fwhm / ps)))) & (Ib > 5 * rms) & (r <= 12)
    peaks = []
    for py, px in zip(*np.nonzero(pk)):
        pra, pdec = [float(t) for t in w.all_pix2world(X[py, px], Y[py, px], 0)]
        peaks.append({"sep_arcsec": round(float(r[py, px]), 2), "peak_snr": round(float(Ib[py, px] / rms), 1), "ra": pra, "dec": pdec})
    OUT["bands"][b] = {"coverage_at_star": c, "pixscale": ps, "flux_mJy": flux_mjy, "err_mJy_bgonly": err_mjy, "snr": flux_mjy / err_mjy,
                       "fw_centroid_off_arcsec": off, "gauss_off_arcsec": goff, "gauss_fwhm_arcsec": float(abs(p[3]) * ps * 2.3548),
                       "peaks_within_12arcsec_gt5sigma": sorted(peaks, key=lambda d: d["sep_arcsec"])}
json.dump(OUT, open(os.path.join(ROOT, "results/imaging/spitzer_A2iii.json"), "w"), indent=1)
for b, v in OUT["bands"].items():
    if isinstance(v, str): print(b, v); continue
    print(b, f"cov={v['coverage_at_star']:.0f} F={v['flux_mJy']:.2f}+-{v['err_mJy_bgonly']:.2f} mJy fwoff={v['fw_centroid_off_arcsec']:.2f}\" gaussoff={v['gauss_off_arcsec']:.2f}\" fwhm={v['gauss_fwhm_arcsec']:.1f}", v["peaks_within_12arcsec_gt5sigma"])
