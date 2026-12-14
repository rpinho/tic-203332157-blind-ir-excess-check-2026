# FREEZE: blind check of TIC 203332157 for a mid-infrared excess (alien_tic203332157_blind_1214)

Written 2026-12-14 before any data on the target (photometry, images, catalog rows, coordinates, literature) were queried or read.
The only thing known is the identifier and that another harness reports an anomaly; its audit and handoff are NOT read until
RESULT_BLIND.md is committed. Changes after this commit go to AMENDMENTS.md with a reason, and are marked pre- or post-outcome.

## Questions
Q1. Does TIC 203332157 show a significant excess over its photosphere at 12 um (W3) and/or 22 um (W4), as measured by a fixed
    statistic and calibrated against matched field stars?
Q2. If yes, which explanation survives: (a) WISE artifact, (b) another source blended in the WISE beam (galaxy, AGN, neighbour star),
    (c) a young star with a primordial/debris disk (mis-aged), (d) a companion (binarity) producing the infrared, or (e) none of
    these (warm dust around a mature star, or by extension waste heat: natural warm dust and a partial Dyson shell cannot be told
    apart with broadband photometry, so (e) is reported as "unexplained excess", never as a technosignature).

## Data (all public, queried after this commit; services used are logged in results/services.json)
- TIC v8.2 (MAST) for the ID -> Gaia DR3 source_id cross-match and coordinates.
- Gaia DR3 gaia_source (astrometry, photometry, RUWE, ipd_frac_multi_peak, ipd_gof_harmonic_amplitude, duplicated_source,
  non_single_star), astrophysical_parameters (teff/logg/mh/ag GSP-Phot, FLAME age/mass, classprob_dsc_combmod_star),
  nss_two_body_orbit, and all Gaia sources within 15".
- 2MASS PSC (J, H, Ks); AllWISE (W1-W4, errors, snr, ph_qual, cc_flags, ext_flg, nb, na, moon_lev, w?sat);
  CatWISE2020 and unWISE (W1/W2 positions and fluxes); NEOWISE-R single exposures (W1/W2 time series).
- Imaging: AllWISE Atlas and/or unWISE coadds W1-W4; Legacy Surveys DR10 Tractor catalog and cutouts (includes WISE W1-W4 forced
  photometry deblended at optical positions); Pan-STARRS DR2 where DR10 has no coverage; Spitzer (SEIP), Herschel (PACS/SPIRE point
  source catalogs) and AKARI (IRC 9/18 um, FIS) if the position is covered; GALEX (NUV/FUV).
- TESS: SPOC/TESS-SPOC/QLP light curves if they exist, otherwise TESScut FFI aperture photometry.
- Youth/activity: SIMBAD object type and bibliography, ROSAT 2RXS, eROSITA eRASS1 (if in its hemisphere), literature membership
  of young associations.

## Photosphere and excess statistic (primary)
Reference locus. All-sky random sample from Gaia DR3 x 2MASS x AllWISE best neighbours: parallax > 5 mas, parallax_over_error > 20,
ruwe < 1.2, |b| > 20 deg, 2MASS ph_qual 'AAA', AllWISE cc_flags '0000', ext_flg 0, 5.5 <= Ks <= 9.0, ordered by random_index, first
20,000 rows that pass. Main sequence: |M_G - running median M_G(bp_rp)| <= 1.0 (dwarfs). If the target is a giant (M_G more than
2 mag above the dwarf median at its colour), the same selection is run on the giant branch instead (M_G < median - 2) and that is
used. Locus_b(bp_rp): running median and robust scatter s_b (1.4826 MAD) of Ks - W_b in bins of 0.1 in BP-RP (merged until >= 50
stars), for b = 3 (stars with w3snr >= 10) and b = 4 (stars with w4snr >= 10). Locus is not tuned after seeing the target.
Excess. E_b = (Ks - W_b)_obs - Locus_b(bp_rp); Sig_b = E_b / sqrt(sig_Ks^2 + sig_Wb^2 + s_b^2).
A band counts as detected only with ph_qual A or B (snr >= 3); a U is an upper limit and never an excess.
De-reddening: if Gaia GSP-Phot ag > 0.1, colours are de-reddened with A_Ks/A_G = 0.078, A_W3/A_G = 0.056, A_W4/A_G = 0.028
(Wang & Chen 2019 ratios scaled to A_G); otherwise none.

Matched-field calibration (empirical false-positive rate). Field stars from Gaia DR3 with |dG| <= 0.5, |d(BP-RP)| <= 0.15, same
luminosity class (dwarf/giant as above), parallax_over_error >= 5, within a cone around the target that grows from 1.0 deg in steps
of 0.5 deg (max 5 deg) until >= 500 stars have an AllWISE best neighbour within 3" and 2MASS Ks. Each gets the same Sig_b (U -> not
an excess, Sig = -inf). p_b = (1 + #{controls with Sig_b >= Sig_b(target)}) / (N + 1). The field controls carry the same noise,
confusion and background-galaxy rate as the target, which the all-sky locus does not.
**Catalog-level excess in band b:** Sig_b >= 3 AND p_b < 0.01. Two bands are tested; both results are reported, no correction
beyond that (a 2-band Bonferroni at 0.005 is also reported).

Secondary (physical) SED: BT-Settl-CIFIST model (SVO theory server) at the Gaia GSP-Phot teff/logg/mh rounded to the grid, scaled by
weighted least squares to BP, G, RP, J, H, Ks (W1, W2 added only if they show no excess vs the model at 3 sigma). If SVO is down, a
blackbody at teff is used and this is disclosed. Excess fluxes in W3/W4 (and any Spitzer/AKARI/Herschel point) are fit with a
single-temperature blackbody -> T_dust and fractional luminosity f = L_IR/L_star (for a Dyson reading, f approximates the covering
factor gamma at temperature T). Reported, not used for the Q1 decision.

## Alternatives, each tested explicitly (applied the same way to the target and to the controls below)
A1 WISE artifact: AllWISE cc_flags in W3/W4 not '0' (D, P, H, O), w3/w4 saturation, moon_lev, nb > 1 (active deblend), source within
   1 arcmin brighter than W1 = 6; visual check of W3/W4 images for cirrus/structure: local background RMS in a 1-3' annulus vs the
   median RMS of 20 random positions within 0.5 deg. ARTIFACT if a flag is set in the excess band, or the image shows the excess
   is a diffuse/structured feature (background RMS > 2x the field median AND no point source at the W1 position).
A2 Blend: (i) any Legacy DR10 Tractor source (or PS1 source) within 12" (W4 beam) other than the star, listed with type and
   W3/W4 forced fluxes; BLEND if DR10 Tractor assigns >= 50% of the measured W3 (or W4) excess flux to other sources, or if a
   non-PSF (galaxy) source lies within 6" (W3) / 12" (W4) with W3/W4 forced S/N >= 3. (ii) Centroids: flux-weighted centroid of the
   W3 and W4 image (AllWISE Atlas or unWISE) in a 9" (W3) / 15" (W4) aperture vs the W1 centroid; BLEND_SUSPECT if the offset exceeds
   max(3 sigma, 1.0") in W3 or max(3 sigma, 2.0") in W4, sigma = 0.5 * FWHM / SNR (FWHM 6.5"/12"). (iii) Higher-resolution data
   (Spitzer IRAC/MIPS, AKARI, Herschel) where present: does the IR peak sit on the star? (iv) Radio counterparts (NVSS/FIRST/VLASS/
   RACS) within 10" as an AGN indicator.
A3 Young / mis-aged: YOUNG if any of: SIMBAD type YSO/TTau*/Orion_V*/Ae*/young-association member; X-ray log(Lx/Lbol) > -4.0
   (ROSAT/eROSITA); TESS rotation period giving a gyrochronology age < 300 Myr (Mamajek & Hillenbrand 2008, FGK only); CMD position
   more than 0.5 mag above the main sequence with ruwe < 1.4 and no NSS solution (pre-main sequence); NEOWISE W1/W2 variability
   (visit-mean reduced chi^2 > 5 and range > 0.2 mag) or TESS dips typical of dippers. Gaia FLAME age is reported but not used
   alone (it is not valid for young or M stars). A young star with excess is "YOUNG_DISK" (natural, explained).
A4 Binarity: ruwe > 1.4, ipd_frac_multi_peak > 5, duplicated_source, non_single_star > 0 or an NSS orbit, Gaia neighbour within 5",
   TESS eclipses. A companion is called the source of the infrared (BINARY_IR) only if a cool companion fitting the W1-W2 colour
   could carry the W3/W4 excess with f consistent with a stellar/brown-dwarf photosphere (i.e. T_dust >= 700 K and the W1/W2 bands
   also in excess); a binary with cold (< 500 K) excess does not explain it.

## Verdict (order of precedence)
NO_EXCESS (Q1 fails in both bands) > ARTIFACT > BLEND > YOUNG_DISK > BINARY_IR > UNEXPLAINED_EXCESS (excess, no alternative
fires; natural warm dust is the default reading). BLEND_SUSPECT or a missing check (no coverage) downgrades UNEXPLAINED_EXCESS to
UNRESOLVED with the missing piece named.

## Controls (run before the target's verdict counts)
C1 null: the matched-field stars themselves. Sig_b >= 3 rate among them is reported; the method is VALIDATED for the null if the rate
   is <= 2% in each band (else the excess rule's sigma is not trusted and only p_b is used).
C2 positives (known warm/hot debris disks, published before this lane): BD+20 307, HD 23514, HD 15407A, HD 145263, HD 113766A,
   HD 166191, ID8 (2MASS J08090250-4858172, NGC 2547), V488 Per, EF Cha, TWA 7. Same pipeline (all-sky locus, Sig rule).
   Pass: >= 8 of 10 flagged Sig >= 3 in W3 or W4. A positive missing WISE/2MASS data is dropped and reported (pass threshold scales
   to 80%). AU Mic is reported as a weak-excess case, not counted.
C3 battery on known blends: Hephaistos D, E, G (identifiers and positions from alien_dyson_stars_1213/lit, the author's own lane;
   reported in the literature as background radio sources) get A2; reported, not tuned on.
If a control fails, the failure is stated and the affected step is reported as not validated. Thresholds are not changed to pass.

## Blind procedure
Steps run by this session and its subagents only. No reading of agy_swarm_1213/alien_tic_203332157_audit/, Antigravity handoffs or
LEADS rows that discuss the star until RESULT_BLIND.md is committed. Literature about the star found by search is allowed (it is not
the other harness's conclusion) but anything citing Antigravity's audit is skipped. After the freeze: COMPARISON.md, then a blind
clean-room Claude referee (`clean-room -- claude -p`, max 3 rounds), release only after PASS.
