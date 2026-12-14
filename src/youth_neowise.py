"""NEOWISE-R single exposures (IRSA neowiser_p1bs_psd) within 3" of the star; FREEZE quality cuts (qual_frame > 0,
cc_flags '0000', saa_sep > 0, moon_masked '00'); per-visit means (gap > 30 d splits visits); W1/W2 visit-mean reduced chi^2
and range; FREEZE VAR rule (chi2_red > 5 AND range > 0.2 mag). AllWISE single-epoch (allwise_p3as_mep) for the early epochs.
Writes data/youth/neowise_raw.csv, data/youth/allwise_mep.csv, results/youth/neowise.json, figures/youth_neowise.png."""
import json, sys, numpy as np, pandas as pd
sys.path.insert(0, "src"); from irsa import query
RA, DEC = 198.412502, -19.634674
cone = f"CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{3/3600}))=1"
try:
    raw = pd.read_csv("data/youth/neowise_raw.csv")
except FileNotFoundError:
    raw = query(f"SELECT ra,dec,mjd,w1mpro,w1sigmpro,w2mpro,w2sigmpro,qual_frame,cc_flags,saa_sep,moon_masked,qi_fact,nb,na FROM neowiser_p1bs_psd WHERE {cone}")
    raw.to_csv("data/youth/neowise_raw.csv", index=False)
try:
    mep = pd.read_csv("data/youth/allwise_mep.csv")
except FileNotFoundError:
    mep = query(f"SELECT ra,dec,mjd,w1mpro_ep,w1sigmpro_ep,w2mpro_ep,w2sigmpro_ep,qi_fact,cc_flags,saa_sep,moon_masked FROM allwise_p3as_mep WHERE {cone}")
    mep.to_csv("data/youth/allwise_mep.csv", index=False)
mm = raw.moon_masked.astype(str).str.zfill(2)
good = raw[(raw.qual_frame > 0) & (raw.cc_flags.astype(str).str.strip() == "0000") & (raw.saa_sep > 0) & (mm == "00")].copy()
def visits(d, t="mjd"):
    d = d.sort_values(t); v = np.cumsum(np.r_[0, np.diff(d[t].values) > 30]); d["visit"] = v; return d
def vmean(d, m, s):
    rows = []
    for v, g in d.dropna(subset=[m, s]).groupby("visit"):
        if len(g) < 3: continue
        rows.append(dict(visit=v, mjd=g.mjd.mean(), n=len(g), mag=g[m].mean(), err=max(g[m].std(ddof=1)/np.sqrt(len(g)), 1e-3)))
    return pd.DataFrame(rows)
good = visits(good)
out = {"n_raw": int(len(raw)), "n_good": int(len(good)), "cuts": "qual_frame>0, cc_flags=='0000', saa_sep>0, moon_masked=='00'"}
vm = {}
for b in ("w1", "w2"):
    t = vmean(good, f"{b}mpro", f"{b}sigmpro"); vm[b] = t
    w = 1/t.err**2; mu = np.sum(w*t.mag)/np.sum(w); chi = np.sum(((t.mag-mu)/t.err)**2)/(len(t)-1)
    slope, icpt = np.polyfit((t.mjd-58000)/365.25, t.mag, 1, w=1/t.err)
    out[b] = dict(n_visits=len(t), weighted_mean=round(mu,4), chi2_red=round(float(chi),2), range_mag=round(float(t.mag.max()-t.mag.min()),4),
                  rms_mag=round(float(t.mag.std(ddof=1)),4), median_visit_err=round(float(t.err.median()),4), slope_mag_per_yr=round(float(slope),5))
    out[b]["VAR"] = bool(chi > 5 and (t.mag.max()-t.mag.min()) > 0.2)
# AllWISE epoch (2010) vs NEOWISE mean
mg = mep[(mep.qi_fact > 0) & (mep.cc_flags.astype(str).str.strip() == "0000") & (mep.saa_sep > 0)].copy()
mg = visits(mg)
for b in ("w1", "w2"):
    t = vmean(mg.rename(columns={f"{b}mpro_ep": f"{b}mpro", f"{b}sigmpro_ep": f"{b}sigmpro"}), f"{b}mpro", f"{b}sigmpro"); vm[b+"_allwise"] = t
    out[b]["allwise_epoch_visits"] = t[["mjd","n","mag","err"]].round(4).to_dict("records")
    if len(t): out[b]["allwise_minus_neowise_mean"] = round(float(t.mag.mean() - out[b]["weighted_mean"]), 4)
out["VAR_any"] = out["w1"]["VAR"] or out["w2"]["VAR"]
pd.concat([vm[k].assign(band=k) for k in vm]).to_csv("results/youth/neowise_visits.csv", index=False)
json.dump(out, open("results/youth/neowise.json", "w"), indent=1); print(json.dumps(out, indent=1))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
for a, b, c in zip(ax, ("w1", "w2"), ("#1f77b4", "#d62728")):
    a.plot(good.mjd, good[f"{b}mpro"], ".", color="0.75", ms=3, label="single exposures (cuts)")
    a.errorbar(vm[b].mjd, vm[b].mag, vm[b].err, fmt="o", color=c, label="NEOWISE visit mean")
    if len(vm[b+"_allwise"]): a.errorbar(vm[b+"_allwise"].mjd, vm[b+"_allwise"].mag, vm[b+"_allwise"].err, fmt="s", color="k", label="AllWISE epochs")
    a.invert_yaxis(); a.set_ylabel(b.upper()+" (mag)")
    a.set_title(f"{b.upper()}: chi2_red={out[b]['chi2_red']}, range={out[b]['range_mag']} mag", fontsize=9)
ax[0].legend(fontsize=7); ax[1].set_xlabel("MJD"); fig.suptitle("TIC 203332157 WISE/NEOWISE light curve", fontsize=10)
fig.tight_layout(); fig.savefig("figures/youth_neowise.png", dpi=130)
