"""TESS time-domain checks (FREEZE A3 rotation/dippers; A4 eclipses) on SPOC S64 120 s, TESS-SPOC S10/37/64, QLP S10/37/64/91.
Per light curve (quality == 0, finite flux): Lomb-Scargle 0.1-15 d on SAP and PDCSAP (QLP: SAP_FLUX / KSPSAP_FLUX or DET_FLUX), peak power,
FAP, semi-amplitude; ACF peak. Flares: points > median + 3.5 sigma (robust, after 0.5-d running median) in >= 3 consecutive
cadences (120 s) or >= 2 (FFI). Dips/eclipses: runs of >= 3 (120 s) / 2 (FFI) points < median - 4 sigma, depth reported.
Gyrochronology: Mamajek & Hillenbrand 2008 (eq. 12-14): log t[Myr] = [log P - log a - b log(B-V - 0.495)]/n, a=0.407, b=0.325,
n=0.566. B-V from BP-RP by linear interpolation in Mamajek's dwarf table (data/youth/EEM_dwarf_colors.txt, 2022 version):
BP-RP 1.587 -> B-V 1.27 (observed), 1.407 -> 1.15 (de-reddened by GSP-Phot E(BP-RP)=0.18). P(300 Myr) computed for both.
Writes results/youth/tess.json, figures/youth_tess.png."""
import glob, json, warnings, numpy as np
warnings.filterwarnings("ignore")
from astropy.io import fits
from astropy.timeseries import LombScargle
def bv_from_bprp(x):
    t = np.array([[1.10,0.884],[1.21,0.990],[1.34,1.090],[1.43,1.150],[1.53,1.240],[1.70,1.340],[1.84,1.400]])  # EEM K2V..K8V-ish rows
    return float(np.interp(x, t[:,0], t[:,1]))
def gyro_age(P, bv): return 10**((np.log10(P) - np.log10(0.407) - 0.325*np.log10(bv-0.495))/0.566)
def gyro_P(age, bv): return 0.407*(bv-0.495)**0.325*age**0.566
def runs(mask, k):
    out = []; i = 0
    while i < len(mask):
        if mask[i]:
            j = i
            while j < len(mask) and mask[j]: j += 1
            if j - i >= k: out.append((i, j))
            i = j
        else: i += 1
    return out
def runmed(t, f, w=0.5):
    m = np.empty_like(f)
    for i in range(len(t)):
        s = np.abs(t - t[i]) < w/2; m[i] = np.median(f[s])
    return m
res = {"bv_obs": bv_from_bprp(1.587), "bv_dered": bv_from_bprp(1.407)}
res["P_at_300Myr_days"] = {k: round(gyro_P(300, res[k]), 2) for k in ("bv_obs", "bv_dered")}
lcs = {}
for fn in sorted(glob.glob("data/youth/tess/*.fits")):
    h = fits.open(fn); d = h[1].data; hdr = h[0].header
    prov = "QLP" if "qlp" in fn else ("TESS-SPOC" if "tess-spoc" in fn else "SPOC")
    sec = int(hdr.get("SECTOR", 0))
    q = d["QUALITY"] if "QUALITY" in d.names else d["QUALITY"]
    cols = (("SAP_FLUX", "KSPSAP_FLUX") if "KSPSAP_FLUX" in d.names else ("SAP_FLUX", "DET_FLUX")) if prov == "QLP" else ("SAP_FLUX", "PDCSAP_FLUX")
    key = f"{prov}_S{sec}"; r = {"file": fn.split("/")[-1], "cadence_s": round(float(np.nanmedian(np.diff(d["TIME"])))*86400, 0)}
    for c in cols:
        t = d["TIME"]; f = d[c]; ok = (q == 0) & np.isfinite(t) & np.isfinite(f)
        t, f = t[ok], f[ok] / np.nanmedian(f[ok])
        if len(t) < 100: r[c] = "too few points"; continue
        ls = LombScargle(t, f); fr, pw = ls.autopower(minimum_frequency=1/15, maximum_frequency=10, samples_per_peak=10)
        ib = np.argmax(pw); P = 1/fr[ib]
        amp = float(np.sqrt(pw[ib]) * np.std(f) * np.sqrt(2))  # approx semi-amplitude
        # ACF on 30-min binned flux
        bins = np.arange(t.min(), t.max()+0.02, 1/48.); idx = np.digitize(t, bins); fb = np.array([np.mean(f[idx==i]) if np.any(idx==i) else np.nan for i in range(1, len(bins))])
        fb = fb - np.nanmean(fb); fb[~np.isfinite(fb)] = 0; ac = np.correlate(fb, fb, "full")[len(fb)-1:]; ac /= ac[0]
        lag = np.arange(len(ac))/48.; sel = (lag > 0.2) & (lag < 15)
        from scipy.signal import find_peaks
        pk, _ = find_peaks(ac[sel]); acfP = float(lag[sel][pk[np.argmax(ac[sel][pk])]]) if len(pk) else None
        acfh = float(ac[sel][pk].max()) if len(pk) else None
        r[c] = dict(n=int(len(t)), span_d=round(float(t.max()-t.min()), 1), LS_P_d=round(float(P), 3), LS_power=round(float(pw[ib]), 3),
                    LS_FAP=float(f"{ls.false_alarm_probability(pw[ib]):.2g}"), semi_amp_ppt=round(amp*1e3, 3), rms_ppt=round(float(np.std(f))*1e3, 3),
                    ACF_P_d=acfP, ACF_height=None if acfh is None else round(acfh, 3))
        if c == cols[1]:
            m = runmed(t, f) if len(t) < 30000 else runmed(t[::1], f)
            resid = f - m; s = 1.4826*np.median(np.abs(resid - np.median(resid)))
            kmin = 3 if r["cadence_s"] <= 130 else 2
            fl = runs(resid > 3.5*s, kmin); dp = runs(resid < -4*s, kmin)
            r["flares"] = [dict(t=round(float(t[i]),4), npts=j-i, peak_ppt=round(float(resid[i:j].max())*1e3, 2)) for i, j in fl]
            r["dips"] = [dict(t=round(float(t[i]),4), npts=j-i, depth_ppt=round(float(-resid[i:j].min())*1e3, 2)) for i, j in dp]
            r["robust_sigma_ppt"] = round(float(s)*1e3, 3)
            lcs[key] = (t, f, m)
    res[key] = r
json.dump(res, open("results/youth/tess.json", "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(len(lcs), 1, figsize=(10, 2.0*len(lcs)))
for a, (k, (t, f, m)) in zip(np.atleast_1d(ax), lcs.items()):
    a.plot(t, (f-1)*1e3, ".", ms=1, color="0.5"); a.plot(t, (m-1)*1e3, "r-", lw=0.8); a.set_ylabel("ppt"); a.set_title(k, fontsize=8)
    lo, hi = np.percentile((f-1)*1e3, [0.5, 99.5]); a.set_ylim(lo-3*(hi-lo)/4, hi+3*(hi-lo)/4)
np.atleast_1d(ax)[-1].set_xlabel("BTJD"); fig.tight_layout(); fig.savefig("figures/youth_tess.png", dpi=110)
