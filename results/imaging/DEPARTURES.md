# imaging worker: departures from FREEZE (2026-12-14)

1. **Legacy Surveys DR10 unavailable (A2(i) primary test not run).** portal.nersc.gov (tractor bricks), legacysurvey.org/viewer
   (cutouts, cat.json) and unwise.me all returned 503/504 from ~10:50 to 11:10 EST; NOIRLab Data Lab TAP returned
   "CannotGetJdbcConnection" for ls_dr10.tractor. No Tractor types or forced flux_w1..w4 could be read. Logged in
   services_imaging.json / services_catalogs.json. A2(i) is therefore **no coverage** until a rerun; `src/imaging_fetch.py`
   retries the cutouts and the Tractor step must be added once NERSC/Data Lab is back.
2. **Substitute (reported, not a frozen test):** a Tractor-like forced fit on the AllWISE Atlas images
   (`src/imaging_forcedfit.py`: star at the band epoch + all CatWISE2020 sources within 45" at fixed positions, shared Gaussian
   PSF). The excess fraction uses an *approximate* K5V photosphere (Ks-W3 = 0.15, Ks-W4 = 0.20), not the frozen locus; for the
   M-dwarf controls that photosphere is wrong, so only the flux fractions are meaningful there. Gaussian-fit S/N is inflated
   (Atlas pixels are correlated).
3. **unWISE images unavailable** (unwise.me 503; IRSA only hosts unWISE W1/W2). A2(ii) centroids are on AllWISE Atlas only.
   Atlas images are PSF-matched-filtered (FWHM ~1.4x native), while the FREEZE sigma uses the native FWHM 6.5"/12"; this makes
   sigma smaller, i.e. the test is stricter (more prone to BLEND_SUSPECT), not looser. Unchanged per FREEZE.
4. **Optical panel / PS1:** PS1 DR2 (MAST) stack and gri cutouts replace Legacy grz in the figure. PS1 is ~1.5 mag shallower
   than DECaLS and cannot see the g~24 galaxies that make the Hephaistos blends.
5. **Implementation choices fixed before looking at outputs** (FREEZE leaves them open): centroid apertures are radii (9" W1/W3,
   15" W4), background = median of a 50-70" annulus, iterative start at Gaia propagated to the AllWISE band mean epoch; W1
   reference centroid uses 9". A1 RMS = 1.4826*MAD in the 1-3' annulus (sigma-clipped std reported as secondary), 20 random
   positions uniform in a 0.5 deg disc, numpy seed 20261214; "point source at W1" = peak within 3" of the W1 centroid > 5x RMS.
6. Spitzer SEIP: only IRAC 5.8 um covers the star (IRAC1 core pixel has zero coverage, edge/mask; IRAC 4.5/8.0 and MIPS24 are
   off the field). There is no 12-24 um image better than WISE.
