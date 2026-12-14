"""IRSA TAP helper (Gaia DR3, AllWISE, 2MASS, CatWISE, unWISE, NEOWISE, SEIP, AKARI). Gaia and WISE/2MASS live in different IRSA
databases, so joins across them use TAP_UPLOAD. Logs usage."""
import json, os, time, threading, pyvo
_LOCK = threading.Lock()
from astropy.table import Table
URL = "https://irsa.ipac.caltech.edu/TAP"
def query(adql, log="results/services.json", tries=3, async_=False, upload=None):
    s = pyvo.dal.TAPService(URL)
    up = None if upload is None else {"up": Table.from_pandas(upload)}
    for i in range(tries):
        try:
            f = s.run_async if async_ else s.run_sync
            r = f(adql, maxrec=5_000_000, uploads=up).to_table().to_pandas()
            break
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(10 * (i + 1))
    with _LOCK:
        try: d = json.load(open(log))
        except Exception: d = {}
        d["irsa_tap"] = URL; json.dump(d, open(log, "w"), indent=1)
    return r
def cone_wise_2mass(ra, dec, r_deg, kmin, kmax):
    """AllWISE and 2MASS PSC rows in a cone (spatially indexed on IRSA), pre-cut on the 2MASS Ks carried by AllWISE (widened by 0.3 mag
    so the final cut is applied on fp_psc k_m). Upload joins against AllWISE were too slow on IRSA (> 2 min for one row)."""
    aw = query(f"""SELECT designation, w1mpro, w1sigmpro, w1snr, w2mpro, w2sigmpro, w2snr, w3mpro, w3sigmpro, w3snr, w4mpro,
      w4sigmpro, w4snr, ph_qual AS wq, cc_flags, ext_flg, nb, tmass_key FROM allwise_p3as_psd
      WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{r_deg}))=1 AND k_m_2mass BETWEEN {kmin-0.3} AND {kmax+0.3}""", async_=True)
    tm = query(f"""SELECT cntr AS pts_key, j_m, h_m, k_m, j_cmsig, h_cmsig, k_cmsig, ph_qual AS tq FROM fp_psc
      WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{r_deg}))=1 AND k_m BETWEEN {kmin-0.3} AND {kmax+0.3}""", async_=True)
    return aw.merge(tm, left_on="tmass_key", right_on="pts_key", how="left")
def attach(gaia, wise, idcol="original_ext_source_id"):
    wise = wise.copy(); wise["designation"] = wise.designation.astype(str).str.strip()
    g = gaia.copy(); g[idcol] = g[idcol].astype(str).str.strip()
    return g.merge(wise.drop_duplicates("designation"), left_on=idcol, right_on="designation", how="left")
