"""Figures: figures/imaging_TIC203332157.png and figures/imaging_hephaistos_DEG.png.
Panels: PS1 gri (Legacy grz unavailable: NERSC outage), [IRAC 5.8 um for the target], AllWISE Atlas W1, W3, W4.
Marks: star at each epoch (Gaia 2016.0, PS1 mean, WISE W3/W4 mean, Spitzer 2005.5), flux-weighted W3/W4 centroids,
CatWISE2020 and PS1 stack sources within 15", radio (VLASS) where present; circles = 6" and 12" radii.
Run: uv run -q --no-project --with astropy,numpy,matplotlib python -I src/imaging_figure.py"""
import json, os, math
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from astropy.io import fits
from astropy.wcs import WCS
from astropy.visualization import make_lupton_rgb, ZScaleInterval
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "data/imaging"); RI = os.path.join(ROOT, "results/imaging")
C = json.load(open(os.path.join(RI, "centroids_A1.json"))); FF = json.load(open(os.path.join(RI, "forcedfit_substitute.json")))
PS = json.load(open(os.path.join(RI, "ps1_stack.json")))
BLUE, ORANGE, AQUA, MAG = "#257de0", "#f47230", "#00b894", "#ee7fac"
HALF = 30.0  # arcsec half-width of every panel
def yr(mjd): return 2000 + (mjd - 51544.5) / 365.25
def prop(g, y):
    return (float(g["ra"]) + float(g["pmra"]) * (y - 2016) / 3.6e6 / math.cos(math.radians(float(g["dec"]))), float(g["dec"]) + float(g["pmdec"]) * (y - 2016) / 3.6e6)
def off(ra, dec, ra0, dec0): return (-(ra - ra0) * math.cos(math.radians(dec0)) * 3600, (dec - dec0) * 3600)  # x = -dRA (east left), y = dDec
def stamp(path, ra0, dec0, ext=0):
    h = fits.open(path)[ext]; w = WCS(h.header); img = h.data.astype(float)
    ny, nx = img.shape; yy, xx = np.mgrid[:ny, :nx]
    r, d = w.all_pix2world(xx, yy, 0)
    X = -(r - ra0) * math.cos(math.radians(dec0)) * 3600; Y = (d - dec0) * 3600
    return img, X, Y
def show(ax, img, X, Y, title):
    m = (np.abs(X) <= HALF) & (np.abs(Y) <= HALF)
    lo, hi = ZScaleInterval().get_limits(img[m & np.isfinite(img)]); hi = max(hi, np.nanpercentile(img[m], 99.7))
    ax.pcolormesh(X, Y, np.arcsinh((img - lo) / (0.1 * (hi - lo) + 1e-9)), cmap="gray_r", shading="auto", rasterized=True,
                  vmin=0, vmax=np.arcsinh(10))
    ax.set_xlim(HALF, -HALF); ax.set_ylim(-HALF, HALF); ax.set_aspect("equal"); ax.set_title(title, fontsize=9)
    ax.tick_params(labelsize=7)
def rgb(ax, name, ra0, dec0, title):
    ims = [stamp(os.path.join(D, f"{name}_ps1_{f}.fits"), ra0, dec0) for f in "irg"]
    X, Y = ims[0][1], ims[0][2]
    arr = [np.nan_to_num(i[0]) for i in ims]; s = [np.nanpercentile(a, 99.5) for a in arr]
    im = make_lupton_rgb(*(a / max(s) * 10 for a in arr), Q=8, stretch=1.0)
    ax.imshow(im, origin="lower", extent=(X[0, 0], X[0, -1], Y[0, 0], Y[-1, 0]))
    ax.set_xlim(HALF, -HALF); ax.set_ylim(-HALF, HALF); ax.set_aspect("equal"); ax.set_title(title, fontsize=9); ax.tick_params(labelsize=7)
def marks(ax, name, R, ra0, dec0, band=None, epochs=None):
    for rad in (6, 12):
        ax.add_patch(plt.Circle((0, 0), rad, fill=False, ls=":", lw=0.8, color=BLUE))
    g = R["gaia"]
    for lab, y, mk in epochs or []:
        x_, y_ = off(*prop(g, y), ra0, dec0); ax.plot(x_, y_, mk, ms=8, mfc="none", mec=BLUE, mew=1.5, label=lab)
    if band:
        c = R["bands"][str(band)]["fw_centroid"]; x_, y_ = off(c[0], c[1], ra0, dec0)
        ax.plot(x_, y_, "x", ms=9, mew=2, color=ORANGE, label=f"W{band} flux-wtd centroid")
    for s in PS.get(name, [])[1:]:
        x_, y_ = off(float(s["raMean"]), float(s["decMean"]), ra0, dec0); ax.plot(x_, y_, "s", ms=8, mfc="none", mec=MAG, mew=1.2)
def main():
    os.makedirs(os.path.join(ROOT, "figures"), exist_ok=True)
    import csv, io, urllib.request, urllib.parse
    # target
    n = "TIC203332157"; R = C[n]; g = R["gaia"]; ra0, dec0 = float(g["ra"]), float(g["dec"])
    ep = [("Gaia 2016.0", 2016.0, "o"), (f"WISE W3/W4 {R['epochs_yr']['3']:.1f}", R["epochs_yr"]["3"], "D"), ("Spitzer 2005.5", 2005.53, "^")]
    nb = (198.4149660, -19.6355301)
    fig, axs = plt.subplots(1, 5, figsize=(17, 4.0), constrained_layout=True)
    rgb(axs[0], n, ra0, dec0, "PS1 gri (Legacy DR10 down)")
    img, X, Y = stamp(os.path.join(D, "seip_IRAC.3.mosaic.fits"), ra0, dec0); show(axs[1], img, X, Y, "Spitzer IRAC 5.8 um (2005)")
    for k, b in enumerate((1, 3, 4)):
        img, X, Y = stamp(os.path.join(D, f"{n}_allwise_w{b}.fits"), ra0, dec0); show(axs[2 + k], img, X, Y, f"AllWISE Atlas W{b}")
    for k, ax in enumerate(axs):
        marks(ax, n, R, ra0, dec0, band=(3 if k == 3 else 4 if k == 4 else None), epochs=ep)
        x_, y_ = off(*nb, ra0, dec0); ax.plot(x_, y_, "P", ms=9, mfc="none", mec=AQUA, mew=1.5, label="CatWISE J131339.59 (ab_flags D: spike)")
        ax.set_xlabel("dRA [\"] (E left)", fontsize=8)
    axs[0].set_ylabel("dDec [\"]", fontsize=8)
    h, l = axs[3].get_legend_handles_labels(); h2, l2 = axs[4].get_legend_handles_labels()
    d = dict(zip(l + l2, h + h2)); d["6\"/12\" radius"] = plt.Line2D([], [], ls=":", color=BLUE)
    fig.legend(d.values(), d.keys(), loc="lower center", ncol=6, fontsize=8, bbox_to_anchor=(0.5, -0.1), frameon=False)
    fig.suptitle("TIC 203332157: no second source carries the W3/W4 flux; centroids sit on the star (offsets 0.33\" W3, 0.19\" W4 vs W1)", fontsize=10)
    fig.savefig(os.path.join(ROOT, "figures/imaging_TIC203332157.png"), dpi=130, bbox_inches="tight")
    # Hephaistos D, E, G
    fig, axs = plt.subplots(3, 4, figsize=(13.5, 10.5), constrained_layout=True)
    radio = {"HephG": (353.88693717, -0.07359592)}  # VLASS QL ep1 component (VizieR J/ApJS/255/30), see catalogs_HephG.json
    for i, n in enumerate(("HephD", "HephE", "HephG")):
        R = C[n]; g = R["gaia"]; ra0, dec0 = float(g["ra"]), float(g["dec"])
        ep = [("Gaia 2016.0", 2016.0, "o"), ("WISE W3/W4 epoch", R["epochs_yr"]["3"], "D")]
        rgb(axs[i, 0], n, ra0, dec0, f"Hephaistos {n[-1]}: PS1 gri")
        for k, b in enumerate((1, 3, 4)):
            img, X, Y = stamp(os.path.join(D, f"{n}_allwise_w{b}.fits"), ra0, dec0); show(axs[i, 1 + k], img, X, Y, f"{n[-1]}: AllWISE W{b}")
        for k, ax in enumerate(axs[i]):
            marks(ax, n, R, ra0, dec0, band=(3 if k == 2 else 4 if k == 3 else None), epochs=ep)
            for nbr in FF[n]["neighbours"]:
                pass
            if n in radio:
                x_, y_ = off(*radio[n], ra0, dec0); ax.plot(x_, y_, "*", ms=11, mfc="none", mec=AQUA, mew=1.3, label="VLASS radio source")
    h, l = [], []
    for ax in (axs[2, 2], axs[2, 3]):
        a, b = ax.get_legend_handles_labels(); h += a; l += b
    d = dict(zip(l, h)); d["PS1 stack source"] = plt.Line2D([], [], marker="s", ls="", mfc="none", mec=MAG)
    fig.legend(d.values(), d.keys(), loc="lower center", ncol=5, fontsize=8, bbox_to_anchor=(0.5, -0.04), frameon=False)
    fig.suptitle("C3 controls (known blends): W3 centroids shift off the star in all three (BLEND_SUSPECT)", fontsize=10)
    fig.savefig(os.path.join(ROOT, "figures/imaging_hephaistos_DEG.png"), dpi=110, bbox_inches="tight")
main()
