"""Secondary (physical) SED of TIC 203332157 (FREEZE 'Secondary (physical) SED'). Worker `sed`.

Inputs (all under data/sed/, pulled by src/sed_pull.py and the curl lines in results/sed/SUMMARY.md):
  BT-Settl-CIFIST spectra (SVO theory server), SVO FPS filter curves, CALSPEC alpha_lyr_stis_012 (Vega), IRSA catalog rows.
Method: synthetic Vega magnitudes m = -2.5 log10(<F>_star / <F>_Vega) through each SVO curve (photon or energy counter per the
SVO DetectorType), so band shapes / colour corrections are handled for star and dust alike. Photosphere scaled by weighted
least squares in magnitude space to BP,G,RP,J,H,Ks; W1/W2 added only if each is within 3 sigma of that model. Excess in bands
> 3 um is fit with a blackbody (single T), beta=1 modified blackbody, and (if supported) two blackbodies.
Run: uv run -q --no-project --with numpy --with scipy --with pandas --with astropy --with extinction --with matplotlib \
     python -I src/sed_fit.py   (from the lane dir)
"""
import json, os, sys
import numpy as np, pandas as pd
from astropy.io import fits
from astropy.io.votable import parse
import extinction

LANE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(LANE, "data/sed"); R = os.path.join(LANE, "results/sed"); F = os.path.join(LANE, "figures")
os.makedirs(R, exist_ok=True)
c_A = 2.99792458e18        # Angstrom/s
h, k, cc, sig = 6.62607e-27, 1.380649e-16, 2.99792458e10, 5.670374e-5
PC = 3.0857e18; LSUN = 3.828e33
rng = np.random.default_rng(20261214)

# ---------------- photometry (catalog rows) ----------------
g = pd.read_csv(f"{D}/gaia.csv").iloc[0]; aw = pd.read_csv(f"{D}/allwise.csv").iloc[0]
cw = pd.read_csv(f"{D}/catwise.csv").iloc[0]; uw = pd.read_csv(f"{D}/unwise.csv").iloc[0]
plx = float(g.parallax); dist = 1000.0 / plx
def gmagerr(flux, ferr): return 2.5 / np.log(10) * ferr / flux
# (band, svo id, mag, stat err, calibration floor). Floors: Gaia DR3 1% (Riello+2021 ZP/passband), 2MASS 0.02 (Cohen+2003 /
# ZP offsets), WISE 2.4/2.8/4.5/5.7% (Jarrett+2011 absolute calibration).
phot = [
 ("BP", "Gaia_Gaia3.Gbp", g.phot_bp_mean_mag, gmagerr(g.phot_bp_mean_flux, g.phot_bp_mean_flux_error), 0.010),
 ("G",  "Gaia_Gaia3.G",   g.phot_g_mean_mag,  gmagerr(g.phot_g_mean_flux,  g.phot_g_mean_flux_error),  0.010),
 ("RP", "Gaia_Gaia3.Grp", g.phot_rp_mean_mag, gmagerr(g.phot_rp_mean_flux, g.phot_rp_mean_flux_error), 0.010),
 ("J",  "2MASS_2MASS.J",  aw.j_m_2mass, aw.j_msig_2mass, 0.02),
 ("H",  "2MASS_2MASS.H",  aw.h_m_2mass, aw.h_msig_2mass, 0.02),
 ("Ks", "2MASS_2MASS.Ks", aw.k_m_2mass, aw.k_msig_2mass, 0.02),
 ("W1", "WISE_WISE.W1", aw.w1mpro, aw.w1sigmpro, 0.024),
 ("W2", "WISE_WISE.W2", aw.w2mpro, aw.w2sigmpro, 0.028),
 ("W3", "WISE_WISE.W3", aw.w3mpro, aw.w3sigmpro, 0.045),
 ("W4", "WISE_WISE.W4", aw.w4mpro, aw.w4sigmpro, 0.057),
]
# cross-checks, not fitted (CatWISE2020 profile-fit mpro; unWISE: Vega nanomaggies -> mag = 22.5 - 2.5 log10 flux)
xcheck = {"W1_catwise": (cw.w1mpro, cw.w1sigmpro), "W2_catwise": (cw.w2mpro, cw.w2sigmpro),
          "W1_unwise": (22.5 - 2.5*np.log10(uw.flux_1), 2.5/np.log(10)*uw.dflux_1/uw.flux_1),
          "W2_unwise": (22.5 - 2.5*np.log10(uw.flux_2), 2.5/np.log(10)*uw.dflux_2/uw.flux_2)}
# Non-detections: survey nominal limits (no catalog row within the search radius; see data/sed/pull_log.json)
ulim = [("AKARI_IRC.S9W", 0.050, "AKARI IRC PSC 9um, 5sig ~50 mJy (Ishihara+2010)"),
        ("AKARI_IRC.L18W", 0.090, "AKARI IRC PSC 18um, 5sig ~90 mJy (Ishihara+2010)"),
        ("IRAS_IRAS.12mu", 0.20, "IRAS FSC 12um ~0.2 Jy (Moshir+1992)"),
        ("IRAS_IRAS.25mu", 0.20, "IRAS FSC 25um ~0.2 Jy (Moshir+1992)")]
far_lim = [(65e4, 2.4, "AKARI FIS BSC 65um ~2.4 Jy"), (90e4, 0.55, "AKARI FIS BSC 90um ~0.55 Jy (Yamamura+2010)"),
           (60e4, 0.20, "IRAS FSC 60um ~0.2 Jy"), (100e4, 1.0, "IRAS FSC 100um ~1 Jy")]

# ---------------- filters, Vega ----------------
def load_filter(name):
    vt = parse(f"{D}/filters/{name}.xml", verify="ignore")
    t = vt.get_first_table(); a = t.array
    p = {pp.name: pp.value for pp in t.params}
    w = np.asarray(a["Wavelength"], float); T = np.clip(np.asarray(a["Transmission"], float), 0, None)
    det = int(p.get("DetectorType", 0) or 0)
    piv = float(p["WavelengthPivot"]); zp = float(p["ZeroPoint"]); lref = float(p["WavelengthRef"])
    return dict(w=w, T=T, det=det, piv=piv, zp_svo=zp, lref=lref)
FILT = {b: load_filter(fid) for b, fid, *_ in phot}
FILT.update({fid: load_filter(fid) for fid, *_ in ulim})
vh = fits.open(f"{D}/alpha_lyr_stis_012.fits")[1].data
vw, vf = np.asarray(vh["WAVELENGTH"], float), np.asarray(vh["FLUX"], float)

def band_mean(wl, fl, f):
    """<F_lambda> through filter f (photon counter weights T*lambda, energy counter T)."""
    m = (wl >= f["w"].min()) & (wl <= f["w"].max())
    ww, ff = wl[m], fl[m]
    if len(ww) < 20:  # coarse spectrum: interpolate onto the filter grid
        ww = f["w"]; ff = np.interp(ww, wl, fl)
    T = np.interp(ww, f["w"], f["T"], left=0, right=0)
    wt = T * ww if f["det"] == 1 else T
    return np.trapezoid(ff * wt, ww) / np.trapezoid(wt, ww)
VEGA = {b: band_mean(vw, vf, f) for b, f in FILT.items()}
# sanity: synthetic Vega F_nu at pivot vs SVO zero point (Jy)
zp_check = {b: dict(svo_Jy=f["zp_svo"], calspec_pivot_Jy=VEGA[b] * f["piv"]**2 / c_A * 1e23) for b, f in FILT.items()}

# ---------------- models ----------------
MODELS = {4200: "fid248", 4300: "fid255", 4400: "fid262", "4400g5": "fid263", "4200g5": "fid249"}
def load_model(tag):
    fn = f"{D}/models/btsettl_cifist_{MODELS[tag]}.txt"
    cache = fn.replace(".txt", ".npz")
    if os.path.exists(cache):
        z = np.load(cache); return z["w"], z["f"]
    a = pd.read_csv(fn, sep=r"\s+", comment="#", header=None, names=["w", "f"]).to_numpy()
    w, f = a[:, 0], a[:, 1]; m = (w > 1000) & (w < 1e7) & np.isfinite(f)
    np.savez_compressed(cache, w=w[m], f=f[m]); return w[m], f[m]

def redden(w, f, AG, fz=None):
    """Apply F99 (R_V=3.1) with A_V chosen so that the band-integrated A_G equals AG."""
    if AG <= 0: return f, 0.0
    a1 = extinction.fitzpatrick99(np.clip(w, 910, 6e4), 1.0, 3.1) * np.where(w > 6e4, (6e4 / w)**1.7, 1.0)
    g0 = band_mean(w, f, FILT["G"])
    from scipy.optimize import brentq
    AV = brentq(lambda av: -2.5*np.log10(band_mean(w, f*10**(-0.4*av*a1), FILT["G"]) / g0) - AG, 0, 3)
    return f * 10**(-0.4 * AV * a1), AV

BANDS = [p[0] for p in phot]; LAM = np.array([FILT[b]["piv"] for b in BANDS]) / 1e4
MOBS = np.array([p[2] for p in phot], float)
SERR = np.array([np.hypot(p[3], p[4]) for p in phot], float)

def prep_case(tag, AG):
    w, f = load_model(tag); fr, AV = redden(w, f, AG)
    msurf = np.array([-2.5*np.log10(band_mean(w, fr, FILT[b]) / VEGA[b]) for b in BANDS])   # surface synthetic mags
    fbol_surf = np.trapezoid(f, w)  # intrinsic (unreddened) bolometric surface flux, erg/s/cm2
    return dict(tag=tag, AG=AG, AV=AV, w=w, f=f, fr=fr, msurf=msurf, fbol_surf=fbol_surf)

def fit_scale(case, mobs, serr, use):
    """WLS of mobs = msurf + dm  (dm = -2.5 log10 scale); returns dm, err, chi2."""
    wt = 1 / serr[use]**2; r = mobs[use] - case["msurf"][use]
    dm = np.sum(wt * r) / np.sum(wt); e = np.sqrt(1 / np.sum(wt))
    return dm, e, float(np.sum(wt * (r - dm)**2))

def photosphere(case, mobs, serr):
    use = np.array([b in ("BP", "G", "RP", "J", "H", "Ks") for b in BANDS])
    dm, e, chi = fit_scale(case, mobs, serr, use)
    added = []
    for b in ("W1", "W2"):
        i = BANDS.index(b); fmod = 10**(-0.4*(case["msurf"][i] + dm)); fobs = 10**(-0.4*mobs[i])
        s = (fobs - fmod) / (fobs * serr[i] * np.log(10) / 2.5)
        if s < 3: use[i] = True; added.append(b)
    dm, e, chi = fit_scale(case, mobs, serr, use)
    return dm, e, chi, use, added

def bnu(lam_um, T):
    nu = cc / (lam_um * 1e-4); x = np.minimum(h * nu / (k * T), 700)
    return 2 * h * nu**3 / cc**2 / np.expm1(x)
DUST_W = np.geomspace(1e4, 1e7, 3000)  # Angstrom grid for dust band integrals
def dust_band_mags(T, beta=0.0):
    """Synthetic mags in each band of a unit-solid-angle (Omega=1) dust spectrum F_nu = (nu/nu_10um)^beta B_nu(T)."""
    lam_um = DUST_W / 1e4; fnu = bnu(lam_um, T) * (10.0 / lam_um)**beta
    flam = fnu * c_A / DUST_W**2
    return flam
def dust_flux_band(T, beta, bands):
    fl = dust_band_mags(T, beta)
    return np.array([band_mean(DUST_W, fl, FILT[b]) for b in bands]), fl
def dust_fbol(T, beta):
    fl = dust_band_mags(T, beta); return np.trapezoid(fl, DUST_W)

TGRID = np.concatenate([np.arange(60, 400, 5), np.arange(400, 2001, 10)]).astype(float)
EXB = ["W1", "W2", "W3", "W4"]
_cache = {}
def unit_bands(beta):
    if beta not in _cache:
        _cache[beta] = (np.array([dust_flux_band(T, beta, EXB)[0] for T in TGRID]),
                        np.array([dust_fbol(T, beta) for T in TGRID]))
    return _cache[beta]

def excess(case, dm, mobs, serr, dm_err):
    """Excess <F_lambda> (erg/s/cm2/A) and error in W1..W4; errors include the photosphere scale error."""
    out = {}
    for b in EXB:
        i = BANDS.index(b); vega = VEGA[b]
        fobs = vega * 10**(-0.4*mobs[i]); fmod = vega * 10**(-0.4*(case["msurf"][i] + dm))
        e = np.hypot(fobs * serr[i] * np.log(10)/2.5, fmod * dm_err * np.log(10)/2.5)
        out[b] = (fobs, fmod, fobs - fmod, e)
    return out

def fit_dust(ex, beta=0.0, bands=EXB):
    U, FB = unit_bands(beta); idx = [EXB.index(b) for b in bands]
    y = np.array([ex[b][2] for b in bands]); e = np.array([ex[b][3] for b in bands])
    best = None; chis = []
    for j, T in enumerate(TGRID):
        u = U[j, idx]; om = max(np.sum(u*y/e**2) / np.sum(u*u/e**2), 0)
        chi = np.sum(((y - om*u)/e)**2); chis.append(chi)
        if best is None or chi < best[0]: best = (chi, T, om, om*FB[j])
    return dict(chi2=best[0], T=best[1], omega=best[2], fbol=best[3], chis=np.array(chis))

def fit_two(ex, Tc_grid=np.arange(60, 600, 10.), Th_grid=np.arange(300, 2001, 25.)):
    U, FB = unit_bands(0.0)
    y = np.array([ex[b][2] for b in EXB]); e = np.array([ex[b][3] for b in EXB]); best = None
    for Tc in Tc_grid:
        uc = U[np.searchsorted(TGRID, Tc)]
        for Th in Th_grid:
            if Th <= Tc + 50: continue
            uh = U[np.searchsorted(TGRID, Th)]
            A = np.vstack([uc/e, uh/e]).T; sol, *_ = np.linalg.lstsq(A, y/e, rcond=None)
            if np.any(sol < 0): continue
            chi = np.sum((y/e - A@sol)**2)
            if best is None or chi < best[0]:
                best = (chi, Tc, Th, sol, sol[0]*FB[np.searchsorted(TGRID, Tc)] + sol[1]*FB[np.searchsorted(TGRID, Th)])
    return best

def run_case(tag, AG, mobs=MOBS, serr=SERR, w4scale=1.0):
    case = CASES[(tag, AG)]
    mo = mobs.copy()
    if w4scale != 1.0: mo[BANDS.index("W4")] -= 2.5*np.log10(w4scale)
    dm, de, chi, use, added = photosphere(case, mo, serr)
    scale = 10**(-0.4*dm)
    fbol_star = scale * case["fbol_surf"]  # dereddened bolometric flux at Earth
    Lstar = 4*np.pi*(dist*PC)**2 * fbol_star / LSUN
    Rstar = np.sqrt(scale) * dist * PC / 6.957e10
    ex = excess(case, dm, mo, serr, de)
    bb = fit_dust(ex, 0.0); mb = fit_dust(ex, 1.0)
    return dict(dm=dm, dm_err=de, chi2_phot=chi, nphot=int(use.sum()), added=added, Lstar=Lstar, Rstar=Rstar,
                fbol_star=fbol_star, ex=ex, bb=bb, mbb=mb, f_bb=bb["fbol"]/fbol_star, f_mbb=mb["fbol"]/fbol_star)

def rdust(T, L): return (278.3 / T)**2 * np.sqrt(L)   # au, blackbody grains

if __name__ == "__main__":
    CASES = {}
    for tag in (4400, 4300, 4200, "4400g5", "4200g5"):
        for AG in (0.0, 0.34):
            CASES[(tag, AG)] = prep_case(tag, AG)
    res = {"distance_pc": dist, "zp_check": zp_check, "cases": {}}
    table = []
    for (tag, AG), case in CASES.items():
        r = run_case(tag, AG)
        exs = {b: dict(obs_mJy=None) for b in EXB}
        row = dict(model=str(tag), AG=AG, AV=round(case["AV"], 3), chi2_phot=r["chi2_phot"], nphot=r["nphot"],
                   W1W2_added=",".join(r["added"]), Lstar=r["Lstar"], Rstar=r["Rstar"],
                   T_bb=r["bb"]["T"], f_bb=r["f_bb"], chi2_bb=r["bb"]["chi2"], R_bb_au=rdust(r["bb"]["T"], r["Lstar"]),
                   T_mbb=r["mbb"]["T"], f_mbb=r["f_mbb"], chi2_mbb=r["mbb"]["chi2"])
        for b in EXB:
            fo, fm, fx, e = r["ex"][b]
            row[f"{b}_ratio"] = fo/fm; row[f"{b}_excess_sig"] = fx/e
        table.append(row)
    tab = pd.DataFrame(table); tab.to_csv(f"{R}/cases.csv", index=False)
    pd.set_option("display.width", 250); print(tab.to_string())

    # ---------- FREEZE-literal case (GSP-Phot grid point 4400/4.5/0.0, A=0) and preferred case ----------
    rf = run_case(4400, 0.0); two_f = fit_two(rf["ex"])
    freeze_literal = dict(model="BT-Settl-CIFIST 4400/4.5/0.0", AG=0.0, chi2_phot=rf["chi2_phot"], nphot=rf["nphot"],
                          W1W2_added=rf["added"], T_bb=rf["bb"]["T"], f_bb=rf["f_bb"], chi2_bb=rf["bb"]["chi2"],
                          two_T=None if two_f is None else dict(chi2=two_f[0], Tc=two_f[1], Th=two_f[2], f=two_f[4]/rf["fbol_star"]))
    # Preferred = lowest chi2_phot over the 10 cases (decided by the optical/NIR fit, not by the dust result)
    ADOPT = min(CASES, key=lambda kk: run_case(*kk)["chi2_phot"]); print("preferred photosphere:", ADOPT)
    r = run_case(*ADOPT); case = CASES[ADOPT]
    perband = []
    for b in BANDS:
        i = BANDS.index(b); vega = VEGA[b]; piv = FILT[b]["piv"]
        fo = vega*10**(-0.4*MOBS[i]); fm = vega*10**(-0.4*(case["msurf"][i] + r["dm"]))
        to_mJy = piv**2/c_A*1e26
        perband.append(dict(band=b, lam_um=piv/1e4, mag=MOBS[i], err_tot=SERR[i], obs_mJy=fo*to_mJy,
                            obs_err_mJy=fo*to_mJy*SERR[i]*np.log(10)/2.5, phot_mJy=fm*to_mJy, ratio=fo/fm,
                            excess_mJy=(fo-fm)*to_mJy,
                            excess_err_mJy=(r["ex"][b][3]*to_mJy if b in EXB else np.nan),
                            excess_sig=((fo-fm)/r["ex"][b][3] if b in EXB else (case["msurf"][i]+r["dm"]-MOBS[i])/SERR[i])))
    pb = pd.DataFrame(perband); pb.to_csv(f"{R}/photometry_adopted.csv", index=False); print(pb.to_string())
    # two-temperature fit
    two = fit_two(r["ex"])
    # upper limits vs dust model predictions
    U, FB = unit_bands(0.0); jb = np.searchsorted(TGRID, r["bb"]["T"])
    ul_rows = []
    for fid, lim, note in ulim:
        f = FILT[fid]; piv = f["piv"]
        pred_d = band_mean(DUST_W, dust_band_mags(r["bb"]["T"]) * r["bb"]["omega"], f)
        pred_s = band_mean(case["w"], case["fr"], f) * 10**(-0.4*r["dm"])
        ul_rows.append(dict(band=fid, lam_um=piv/1e4, limit_mJy=lim*1e3, predicted_total_mJy=(pred_d+pred_s)*piv**2/c_A*1e26, note=note))
    for lam, lim, note in far_lim:
        fnu = bnu(lam/1e4, r["bb"]["T"]) * r["bb"]["omega"]
        ul_rows.append(dict(band=note.split()[0]+f"_{lam/1e4:.0f}", lam_um=lam/1e4, limit_mJy=lim*1e3, predicted_total_mJy=fnu*1e26, note=note))
    uldf = pd.DataFrame(ul_rows); uldf.to_csv(f"{R}/upper_limits.csv", index=False); print(uldf.to_string())
    # Cold dust allowed by IRAS 60um limit (50 K blackbody): max f
    cold = {}
    for Tc in (30, 50, 80):
        om = 0.2e-23 / bnu(60.0, Tc); cold[Tc] = om * sig * Tc**4 / np.pi / r["fbol_star"]

    # ---------- Monte Carlo: photometric errors + Teff choice (4200/4300/4400, A=0) ----------
    N = 2000; mc = []
    tags = [4200, 4300, 4400]
    for n in range(N):
        tag = tags[rng.integers(3)]
        mo = MOBS + rng.normal(0, SERR)
        rr = run_case(tag, 0.0, mobs=mo)
        mc.append(dict(tag=tag, Lstar=rr["Lstar"], T_bb=rr["bb"]["T"], f_bb=rr["f_bb"], T_mbb=rr["mbb"]["T"], f_mbb=rr["f_mbb"],
                       R_bb=rdust(rr["bb"]["T"], rr["Lstar"]), W3sig=rr["ex"]["W3"][2]/rr["ex"]["W3"][3],
                       W4sig=rr["ex"]["W4"][2]/rr["ex"]["W4"][3], W3ratio=rr["ex"]["W3"][0]/rr["ex"]["W3"][1],
                       W4ratio=rr["ex"]["W4"][0]/rr["ex"]["W4"][1], W1ratio=rr["ex"]["W1"][0]/rr["ex"]["W1"][1],
                       W2ratio=rr["ex"]["W2"][0]/rr["ex"]["W2"][1], W1W2_added=",".join(rr["added"])))
    mcd = pd.DataFrame(mc); mcd.to_csv(f"{R}/mc_draws.csv", index=False)
    q = lambda x: [float(np.percentile(x, p)) for p in (16, 50, 84)]
    mcsum = {c: q(mcd[c]) for c in mcd.columns if c not in ("tag", "W1W2_added")}
    mcsum["frac_W1W2_both_added"] = float(np.mean(mcd.W1W2_added == "W1,W2"))
    # W4 red-source sensitivity (W4 flux x0.92; Wright+2010 red-source W4 discrepancy)
    r92 = run_case(*ADOPT, w4scale=0.92)
    # Delta-chi2 = 1 interval on T for the adopted single BB
    ch = r["bb"]["chis"]; okT = TGRID[ch <= ch.min() + 1]

    out = dict(distance_pc=dist, zp_check=zp_check, freeze_literal=freeze_literal, adopted=dict(model=f"BT-Settl-CIFIST {ADOPT[0]} (A_G={ADOPT[1]})", AG=ADOPT[1],
               chi2_phot=r["chi2_phot"], nphot=r["nphot"], W1W2_added=r["added"], Lstar_Lsun=r["Lstar"], Rstar_Rsun=r["Rstar"],
               T_bb=r["bb"]["T"], T_bb_dchi1=[float(okT.min()), float(okT.max())], chi2_bb=r["bb"]["chi2"], f_bb=r["f_bb"],
               R_bb_au=rdust(r["bb"]["T"], r["Lstar"]), T_mbb=r["mbb"]["T"], f_mbb=r["f_mbb"], chi2_mbb=r["mbb"]["chi2"],
               R_mbb_au=rdust(r["mbb"]["T"], r["Lstar"])),
               two_temperature=(None if two is None else dict(chi2=two[0], Tc=two[1], Th=two[2], f=two[4]/r["fbol_star"])),
               w4x0p92=dict(T_bb=r92["bb"]["T"], f_bb=r92["f_bb"]), cold_dust_max_f_IRAS60=cold, mc=mcsum, N_mc=N,
               xcheck_mags=xcheck, sfd_ebv="0.0910 (SFD98), 0.0782 (S&F11) total column, IRSA DUST")
    json.dump(out, open(f"{R}/sed_results.json", "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in out.items() if k != "zp_check"}, indent=1, default=float))
    print(json.dumps(zp_check, indent=1, default=float))

    # ---------- figure ----------
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, (ax, axr) = plt.subplots(2, 1, figsize=(7.5, 6.5), sharex=True, gridspec_kw=dict(height_ratios=[3, 1.2], hspace=0.05))
    w, fr = case["w"], case["fr"] * 10**(-0.4*r["dm"])
    lw = np.geomspace(3000, 1.5e6, 1500); fl_s = np.interp(lw, w, fr)
    # smooth model for display
    ker = np.ones(25) / 25; ax.plot(lw/1e4, np.convolve(lw*fl_s, ker, "same"), color="0.45", lw=1, label=f"BT-Settl-CIFIST {ADOPT[0]} (best photosphere), A=0")
    cf = CASES[(4400, 0.0)]; ax.plot(lw/1e4, np.convolve(lw*np.interp(lw, cf["w"], cf["fr"])*10**(-0.4*rf["dm"]), ker, "same"), ":", color="C2", lw=0.8, label="4400/4.5 A=0 (FREEZE GSP-Phot grid point)")
    lam_um = lw / 1e4
    for beta, ls, col, lab in ((0.0, "-", "C3", f"blackbody T={r['bb']['T']:.0f} K, f={r['f_bb']:.3f}"),
                               (1.0, "--", "C1", f"mod. BB beta=1 T={r['mbb']['T']:.0f} K, f={r['f_mbb']:.3f}")):
        res_ = r["bb"] if beta == 0 else r["mbb"]
        fnu = bnu(lam_um, res_["T"]) * (10.0/lam_um)**beta * res_["omega"]; ld = fnu * c_A / lw**2 * lw
        ax.plot(lam_um, ld, ls, color=col, lw=1, label=lab)
        if beta == 0: ax.plot(lam_um, ld + np.convolve(lw*fl_s, ker, "same"), color="k", lw=1.2, label="photosphere + BB")
    for _, p in pb.iterrows():
        lam = p.lam_um*1e4; lf = p.obs_mJy*1e-26*c_A/lam**2*lam; le = p.obs_err_mJy*1e-26*c_A/lam**2*lam
        ax.errorbar(p.lam_um, lf, yerr=le, fmt="o", color="C0", ms=4, zorder=5)
    for _, u in uldf.iterrows():
        lam = u.lam_um*1e4; lf = u.limit_mJy*1e-26*c_A/lam**2*lam
        ax.errorbar(u.lam_um, lf, yerr=0.3*lf, uplims=True, fmt="v", color="0.6", ms=4)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(3e-15, 4e-10); ax.set_xlim(0.3, 120)
    ax.set_ylabel(r"$\lambda F_\lambda$ (erg s$^{-1}$ cm$^{-2}$)"); ax.legend(fontsize=7, loc="lower left")
    ax.set_title("TIC 203332157 (Gaia DR3 3507313007364356608): SED, blind lane", fontsize=9)
    axr.axhline(1, color="0.5", lw=0.8)
    axr.errorbar(pb.lam_um, pb.ratio, yerr=pb.ratio*pb.err_tot*np.log(10)/2.5, fmt="o", color="C0", ms=4)
    axr.set_yscale("log"); axr.set_ylabel("obs / photosphere"); axr.set_xlabel(r"wavelength ($\mu$m)")
    fig.savefig(f"{F}/sed_tic203332157.png", dpi=150, bbox_inches="tight"); fig.savefig(f"{F}/sed_tic203332157.pdf", bbox_inches="tight")
