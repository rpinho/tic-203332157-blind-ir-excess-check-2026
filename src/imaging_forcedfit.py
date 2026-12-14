"""SUBSTITUTE for FREEZE A2(i) while Legacy Surveys DR10 (NERSC, Data Lab) is down: a Tractor-like forced fit on the
AllWISE Atlas W1-W4 images. Fixed positions = the star (Gaia DR3 propagated to the band's mean AllWISE epoch) + every
CatWISE2020 source within 45" (catalog positions). Model = sum of circular Gaussians with ONE shared FWHM per band, free within 0.7-1.5x the nominal Atlas FWHM (8.4/9.2/11/18") +
free amplitudes + flat background, fit by least squares on a stamp of radius 45" (W1-W3) / 60" (W4).
Reports the fraction of the band flux assigned to non-star components within 12", and to each, plus that as a fraction of the
approximate EXCESS (photosphere assumed Ks - W3 = 0.15, Ks - W4 = 0.20 for a K5V, Vega; approximate, the frozen locus is
computed by another worker). Run: uv run -q --no-project --with astropy,numpy,scipy,certifi python -I src/imaging_forcedfit.py"""
import csv, io, json, math, os, ssl, urllib.parse, urllib.request
import certifi, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.wcs.utils import proj_plane_pixel_scales
from scipy.optimize import least_squares
ssl._create_default_https_context = lambda: ssl.create_default_context(cafile=certifi.where())
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "data/imaging")
C = json.load(open(os.path.join(ROOT, "results/imaging/centroids_A1.json")))
KS = {"TIC203332157": 9.842}
def irsa(q):
    d = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}).encode()
    return list(csv.DictReader(io.StringIO(urllib.request.urlopen("https://irsa.ipac.caltech.edu/TAP/sync", d, timeout=180).read().decode())))
ZP = {1: 309.540, 2: 171.787, 3: 31.674, 4: 8.363}  # Jy, Vega zero points (Jarrett+2011)
OUT = {}
for name, R in C.items():
    g = R["gaia"]; ra0, dec0 = float(g["ra"]), float(g["dec"])
    cw = irsa(f"SELECT source_name,ra,dec,w1mpro,w2mpro,ab_flags,n_aw FROM catwise_2020 WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra0},{dec0},{45/3600}))=1")
    tm = irsa(f"SELECT k_m FROM fp_psc WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra0},{dec0},{3/3600}))=1")
    ks = float(tm[0]["k_m"]) if tm else float("nan")
    # drop the CatWISE entry of the star itself (nearest within 2")
    def sep(a, d): return 3600 * math.hypot((a - ra0) * math.cos(math.radians(dec0)), d - dec0)
    others = [r for r in cw if sep(float(r["ra"]), float(r["dec"])) > 2.0]
    OUT[name] = {"Ks": ks, "neighbours": [{"name": r["source_name"], "sep": round(sep(float(r["ra"]), float(r["dec"])), 2), "w1": r["w1mpro"], "w2": r["w2mpro"], "ab_flags": r["ab_flags"], "n_aw": r["n_aw"]} for r in others], "bands": {}}
    for b in (1, 2, 3, 4):
        h = fits.open(os.path.join(D, f"{name}_allwise_w{b}.fits"))[0]; img = h.data.astype(float); w = WCS(h.header)
        zp = h.header["MAGZP"]; ps = proj_plane_pixel_scales(w)[1] * 3600
        bb = str(b) if str(b) in R["star_at_epoch"] else ("1" if b == 2 else str(b))
        sra, sdec = R["star_at_epoch"][bb]
        comps = [(sra, sdec)] + [(float(r["ra"]), float(r["dec"])) for r in others]
        xy = [tuple(float(t) for t in w.all_world2pix(a, d, 0)) for a, d in comps]
        rad = 45 if b < 4 else 60
        x0, y0 = xy[0]; hw = int(rad / ps) + 1; xi, yi = int(round(x0)), int(round(y0))
        st = img[yi - hw:yi + hw + 1, xi - hw:xi + hw + 1]; yy, xx = np.mgrid[yi - hw:yi + hw + 1, xi - hw:xi + hw + 1]
        m = (np.hypot(xx - x0, yy - y0) * ps <= rad) & np.isfinite(st)
        X, Y, V = xx[m], yy[m], st[m]
        def model(p):
            s = p[0]; out = np.full(V.shape, p[1])
            for k, (cx, cy) in enumerate(xy): out += p[2 + k] * np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (2 * s * s))
            return out
        s0 = {1: 8.4, 2: 9.2, 3: 11.0, 4: 18.0}[b] / ps / 2.3548
        p0 = [s0, np.median(V)] + [max(np.max(V) - np.median(V), 1.0) * (1 if k == 0 else 0.01) for k in range(len(xy))]
        lo = [0.7 * s0, -np.inf] + [-np.inf] * len(xy); hi = [1.5 * s0, np.inf] + [np.inf] * len(xy)
        fit = least_squares(lambda p: model(p) - V, p0, bounds=(lo, hi))
        p = fit.x; s = p[0]; fl = [2 * math.pi * a * s * s for a in p[2:]]
        J = fit.jac; res = fit.fun; dof = max(1, len(V) - len(p)); cov = np.linalg.pinv(J.T @ J) * (res @ res) / dof
        efl = [2 * math.pi * s * s * math.sqrt(max(cov[2 + k, 2 + k], 0)) for k in range(len(xy))]
        within12 = [k for k in range(1, len(xy)) if sep(*comps[k]) <= 12]
        tot = sum(fl[k] for k in [0] + within12)
        mag = [zp - 2.5 * math.log10(f) if f > 0 else None for f in fl]
        band = {"fwhm_arcsec": float(abs(s) * ps * 2.3548), "star_flux_DN": fl[0], "star_mag_gauss": mag[0],
                "components": [{"sep": round(sep(*comps[k]), 2), "flux_DN": fl[k], "err_DN": efl[k], "snr": fl[k] / efl[k] if efl[k] else None, "mag_gauss": mag[k]} for k in range(1, len(xy))],
                "frac_flux_to_others_within12": (sum(fl[k] for k in within12) / tot) if tot > 0 else None}
        if b in (3, 4) and np.isfinite(ks):
            cphot = {3: 0.15, 4: 0.20}[b]
            aw = float(R["allwise"][f"w{b}mpro"]) if R["allwise"].get(f"w{b}mpro") else None
            if aw:
                ftot = ZP[b] * 10 ** (-aw / 2.5); fph = ZP[b] * 10 ** (-(ks - cphot) / 2.5); exc = ftot - fph
                f_oth = band["frac_flux_to_others_within12"] * ftot if band["frac_flux_to_others_within12"] is not None else None
                band.update({"allwise_flux_mJy": 1e3 * ftot, "approx_photosphere_mJy": 1e3 * fph, "approx_excess_mJy": 1e3 * exc,
                             "others_flux_mJy": 1e3 * f_oth if f_oth is not None else None,
                             "frac_EXCESS_to_others": (f_oth / exc) if (f_oth is not None and exc > 0) else None})
        OUT[name]["bands"][b] = band
json.dump(OUT, open(os.path.join(ROOT, "results/imaging/forcedfit_substitute.json"), "w"), indent=1)
for n, o in OUT.items():
    print(n, "Ks", o["Ks"], "neighbours:", [(x["sep"], x["w1"], x["w2"], x["ab_flags"], x["n_aw"]) for x in o["neighbours"] if x["sep"] <= 15])
    for b, v in o["bands"].items():
        near = [(c["sep"], round(c["flux_DN"] / v["star_flux_DN"], 3), round(c["snr"] or 0, 1)) for c in v["components"] if c["sep"] <= 15]
        print(f"  W{b} fwhm={v['fwhm_arcsec']:.1f} frac_others12={v['frac_flux_to_others_within12']}", "near(sep, f/fstar, snr):", near,
              {k: round(v[k], 3) for k in ("approx_excess_mJy", "others_flux_mJy", "frac_EXCESS_to_others") if v.get(k) is not None})
