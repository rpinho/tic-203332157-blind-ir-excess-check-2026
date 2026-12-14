"""UVW (heliocentric, U toward GC) from Gaia DR3 + RV, and BANYAN Sigma membership (Gagne et al. 2018; 2026 MOCAdb models).
Run: uv run -q --no-project --with git+https://github.com/jgagneastro/banyan_sigma.git --with astropy python src/youth_kinematics.py"""
import json, numpy as np, astropy.units as u
from astropy.coordinates import SkyCoord, Galactic
ra, dec, plx, eplx = 198.41250203717, -19.63467361361, 9.4853, 0.0167
pmra, epmra, pmdec, epmdec, rv, erv = 81.032, 0.020, -40.827, 0.010, 28.96, 0.65
def uvw(p, pa, pd, r):
    c = SkyCoord(ra=ra*u.deg, dec=dec*u.deg, distance=(1000/p)*u.pc, pm_ra_cosdec=pa*u.mas/u.yr, pm_dec=pd*u.mas/u.yr, radial_velocity=r*u.km/u.s).galactic
    v = c.velocity.d_xyz.to(u.km/u.s).value; x = c.cartesian.xyz.to(u.pc).value
    return v, x
v, x = uvw(plx, pmra, pmdec, rv)
rng = np.random.default_rng(1); mc = np.array([uvw(rng.normal(plx,eplx), rng.normal(pmra,epmra), rng.normal(pmdec,epmdec), rng.normal(rv,erv))[0] for _ in range(300)])
out = {"UVW_kms": v.round(2).tolist(), "UVW_err": mc.std(0).round(2).tolist(), "XYZ_pc": x.round(1).tolist(),
       "speed_kms": float(np.linalg.norm(v).round(2))}
# Published young-group UVW centres (Gagne+2018 BANYAN Sigma Table; Torres+2008) for reference
groups = {"beta Pic MG": (-10.9,-16.0,-9.0), "AB Dor MG": (-7.1,-27.2,-13.8), "Tuc-Hor": (-9.8,-20.9,-1.0), "Columba": (-12.2,-21.3,-5.6),
          "Carina": (-10.7,-21.9,-5.5), "Argus": (-21.5,-12.2,-4.6), "TW Hya": (-11.1,-18.9,-5.6), "LCC": (-7.8,-20.5,-6.0),
          "UCL": (-5.1,-19.7,-4.6), "Hyades": (-41.7,-19.2,-1.3), "Octans": (-14.5,-3.6,-11.2), "32 Ori": (-12.8,-18.8,-9.0),
          "Carina-Near": (-25.9,-18.5,-2.0), "Ursa Major": (14.9,1.0,-10.7)}
out["dUVW_to_group_kms"] = {k: round(float(np.linalg.norm(v-np.array(g))),1) for k,g in groups.items()}
try:
    from banyan_sigma import membership_probability
    o = membership_probability(ra=ra, dec=dec, pmra=pmra, epmra=epmra, pmdec=pmdec, epmdec=epmdec, plx=plx, eplx=eplx, rv=rv, erv=erv, use_plx=True, use_rv=True)
    al = o['ALL'].iloc[0].astype(float).sort_values(ascending=False)
    out["banyan_top_probs"] = {k: float(f"{v:.3g}") for k, v in al.head(6).items()}
    out["banyan_n_hypotheses"] = int(len(al))
    out["banyan_best"] = al.index[0]
    yg = [c for c in al.index if c != 'FIELD']
    out["banyan_max_nonfield"] = {al[yg].idxmax(): float(f"{al[yg].max():.3g}")}
    o['ALL'].to_csv('data/youth/banyan_ALL_probs.csv')
except Exception as e:
    out["banyan_error"] = str(e)[:300]
json.dump(out, open("results/youth/kinematics.json","w"), indent=1); print(json.dumps(out, indent=1))
