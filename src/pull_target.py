"""Target rows: Gaia DR3 + AP, Gaia neighbours 15", AllWISE (with 2MASS) and 2MASS PSC within 15". IRSA TAP (ESA archive was down
2026-12-14; ARI now serves only DR4). NSS tables are not on IRSA: non_single_star in gaia_source is used (disclosed)."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from irsa import query
SID = 3507313007364356608
t = query(f"""SELECT g.*, ap.teff_gspphot, ap.logg_gspphot, ap.mh_gspphot, ap.ag_gspphot, ap.age_flame, ap.mass_flame,
 ap.lum_flame, ap.radius_flame, ap.classprob_dsc_combmod_star, ap.teff_esphs, ap.spectraltype_esphs, ap.ew_espels_halpha,
 ap.activityindex_espcs, ap.flags_flame, ap.evolstage_flame
 FROM gaia_dr3_source g LEFT JOIN gaia_dr3_astrophys_param ap ON g.source_id = ap.source_id WHERE g.source_id = {SID}""")
t.T.to_csv("data/target_gaia.csv")
ra, dec = float(t.ra[0]), float(t.dec[0])
cone = lambda r: f"CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{r/3600}))=1"
nb = query(f"""SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, pmra, pmdec, ruwe, astrometric_params_solved
 FROM gaia_dr3_source WHERE {cone(15)}""")
nb.to_csv("data/target_gaia_neighbours15.csv", index=False)
aw = query(f"SELECT * FROM allwise_p3as_psd WHERE {cone(15)}"); aw.T.to_csv("data/target_allwise15.csv")
bn = query(f"SELECT * FROM gaia_dr3_allwise_best_neighbour WHERE source_id={SID}"); bn.T.to_csv("data/target_allwise_bn.csv")
tm = query(f"SELECT * FROM fp_psc WHERE {cone(15)}"); tm.T.to_csv("data/target_2mass15.csv")
pd = __import__("pandas"); pd.set_option("display.width", 250)
print(t[['source_id','ra','dec','ref_epoch','parallax','parallax_over_error','pmra','pmdec','phot_g_mean_mag','bp_rp','ruwe','ipd_frac_multi_peak',
 'ipd_gof_harmonic_amplitude','duplicated_source','non_single_star','radial_velocity','radial_velocity_error','teff_gspphot','logg_gspphot',
 'mh_gspphot','ag_gspphot','age_flame','evolstage_flame','flags_flame','classprob_dsc_combmod_star','spectraltype_esphs','ew_espels_halpha',
 'activityindex_espcs','phot_variable_flag','phot_bp_rp_excess_factor','l','b']].T.to_string())
print(nb.to_string()); print(bn.T.to_string())
cols=['designation','ra','dec','w1mpro','w1sigmpro','w1snr','w2mpro','w2sigmpro','w2snr','w3mpro','w3sigmpro','w3snr','w4mpro','w4sigmpro',
 'w4snr','ph_qual','cc_flags','ext_flg','nb','na','moon_lev','w1sat','w2sat','w3sat','w4sat','w1rchi2','w3rchi2','w4rchi2','w3mag','w3sigm','w4mag','w4sigm',
 'w3flg','w4flg','w3nm','w3m','w4nm','w4m','w1mag','w2mag','tmass_key','j_m_2mass','j_msig_2mass','h_m_2mass','h_msig_2mass','k_m_2mass','k_msig_2mass']
print(aw[[c for c in cols if c in aw.columns]].T.to_string())
print(tm[[c for c in ['designation','ra','decl','dec','j_m','j_cmsig','h_m','h_cmsig','k_m','k_cmsig','ph_qual','rd_flg','cc_flg','bl_flg','gal_contam','prox','pts_key'] if c in tm.columns]].T.to_string())
