# youth: departures from FREEZE / brief (2026-12-14)

1. SIMBAD CDS sim-tap returned 404; the CfA mirror (simbad.cfa.harvard.edu) answered. VizieR CDS returned 404; the CfA mirror
   (vizier.cfa.harvard.edu asu-tsv) was used for 2RXS, RASS BSC/FSC, eRASS1 Main, RAVE DR6 (III/283) and Gaia NSS (I/357).
2. Gaia NSS: ESA archive gave a syntax error and ARI Heidelberg gave 500. The NSS check used VizieR I/357 (all 15 tables, 5" cone).
   non_single_star = 0 in gaia_source already means the star is in no NSS table, so this is a consistency check only.
3. ROSAT: no 2RXS/BSC/FSC source within 10'. The ROSAT limit used (1e-13 cgs) is a typical 2RXS detection limit, not a measured
   limit at this position. The X-ray test therefore rests on eROSITA (eRASS1 DR1 and eRASS:3 DR2 upper limits from eRODat).
4. Gyrochronology: MH08 is calibrated for roughly B-V 0.5-0.9. The star has B-V ~ 1.13-1.27 (from BP-RP via Mamajek's table),
   so the age-period relation is extrapolated. This only matters if a period were detected; none was.
5. Rotation: FREEZE gives no detection rule for a TESS period. Used here: a period counts only if it is consistent within 10%
   across sectors and pipelines. This rule was set after seeing the per-sector LS peaks (post-hoc); it is
   disclosed as post-hoc. The amplitude argument (< 0.6 ppt) is given alongside so the verdict does not depend on this rule.
6. Secondary long-term photometry (ASAS-SN, ZTF) skipped: ZTF saturates near r ~ 12.5-13 (star r ~ 12.9) and ASAS-SN Sky
   Patrol needs its own client. NEOWISE (2014-2024) and AllWISE (2010) cover the long baseline in W1/W2 instead.
7. BANYAN Sigma installed from the author's GitHub (jgagneastro/banyan_sigma), not PyPI (no PyPI package).
