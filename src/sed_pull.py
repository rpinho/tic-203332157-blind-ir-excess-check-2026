"""SED photometry pull for TIC 203332157 (worker `sed`). All via IRSA TAP. Writes data/sed/*.csv and data/sed/pull_log.json."""
import sys, os, json; sys.path.insert(0, os.path.dirname(__file__))
from irsa import query
RA, DEC = 198.412502, -19.634674   # Gaia DR3 ep2016.0
cone = lambda r, ra="ra", dec="dec": f"CONTAINS(POINT('ICRS',{ra},{dec}),CIRCLE('ICRS',{RA},{DEC},{r/3600}))=1"
jobs = {  # table: (radius arcsec, columns, ra col, dec col)
 "gaia": ("gaia_dr3_source", 2, "source_id,ra,dec,phot_g_mean_flux,phot_g_mean_flux_error,phot_bp_mean_flux,phot_bp_mean_flux_error,"
          "phot_rp_mean_flux,phot_rp_mean_flux_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,phot_bp_rp_excess_factor,parallax,parallax_error", "ra", "dec"),
 "allwise": ("allwise_p3as_psd", 5, "*", "ra", "dec"),
 "catwise": ("catwise_2020", 5, "*", "ra", "dec"),
 "unwise": ("unwise_2019", 5, "*", "ra", "dec"),
 "akari_irc": ("akari_irc", 15, "*", "ra", "dec"),
 "akari_fis": ("akari_fis", 40, "*", "ra", "dec"),
 "iraspsc": ("iraspsc", 90, "*", "ra", "dec"),
 "irasfsc": ("irasfsc", 90, "*", "ra", "dec"),
 "seip": ("spitzer.seip_science", 6, "*", "ra", "dec"),
 "hppsc70": ("ppsc_70", 15, "*", "ra", "dec"),
 "hppsc100": ("ppsc_100", 15, "*", "ra", "dec"),
 "hppsc160": ("ppsc_160", 20, "*", "ra", "dec"),
 "spsc250": ("spsc250", 25, "*", "ra", "dec"),
 "msx": ("msxc6", 30, "*", "ra", "dec"),
}
log = {}
for k, (tab, r, cols, rc, dc) in jobs.items():
    try:
        t = query(f"SELECT {cols} FROM {tab} WHERE {cone(r, rc, dc)}")
        t.to_csv(f"data/sed/{k}.csv", index=False); log[k] = {"table": tab, "radius_arcsec": r, "nrows": len(t)}
    except Exception as e:
        log[k] = {"table": tab, "radius_arcsec": r, "error": str(e)[:300]}
    print(k, log[k])
json.dump(log, open("data/sed/pull_log.json", "w"), indent=1)
