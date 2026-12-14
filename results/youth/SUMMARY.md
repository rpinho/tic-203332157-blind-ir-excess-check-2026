# youth: FREEZE A3 (young / mis-aged) and A4 (binarity) for TIC 203332157

Worker `youth`, 2026-12-14. Scripts: `src/youth_*.py` (rerun from the lane root). Data: `data/youth/`. Figures:
`figures/youth_neowise.png`, `figures/youth_cmd.png`, `figures/youth_tess.png`. Departures: `results/youth/DEPARTURES.md`.

## Verdicts
- **A3 YOUNG: no.** None of the five FREEZE criteria fires (table below). Kinematics and literature also point to an old field star.
- **A4 BINARY_IR: no.** No binarity indicator fires, and the FREEZE BINARY_IR condition (W1/W2 also in excess, T_dust >= 700 K)
  fails: W1 and W2 are photospheric.

| FREEZE A3 criterion | Measurement | Fires? |
|---|---|---|
| SIMBAD type YSO/TTau*/Orion_V*/Ae*/young-assoc. member | main_id UCAC4 352-065533, otype PM* (also *, MIR, NIR). No association. | no |
| X-ray log(Lx/Lbol) > -4.0 | Not detected. eRASS:3 (DR2) UL 3.1e-14 cgs (0.2-2.3 keV) gives log Lx < 28.61 and log(Lx/Lbol) < -4.01 (A_G=0) / -4.15 (A_G=0.34 or FLAME L). eRASS1 alone: < -3.56. | no (limit just below the threshold, see caveat) |
| TESS gyro age < 300 Myr (MH08) | No coherent rotation period. PDCSAP LS peaks 10.5, 5.6, 8.7, 9.7 d across sectors and pipelines (inconsistent), semi-amplitudes 0.26-0.55 ppt. P(300 Myr) = 8.9-9.5 d. | no |
| CMD > 0.5 mag above MS (ruwe < 1.4, no NSS) | M_G 7.391 at BP-RP 1.587. Field dwarf median M_G 7.35 (scatter 0.15). Height -0.04 mag (-0.17 with GSP-Phot A_G). | no |
| NEOWISE VAR (chi2_red > 5 AND range > 0.2) or TESS dips | W1: chi2_red 2.7, range 0.027. W2: chi2_red 11.4, range 0.087. TESS: no dips (>= 4 sigma runs) in 8 light curves. | no |

## A3 details
1. **SIMBAD** (CfA mirror; CDS 404). One object within 15": UCAC4 352-065533, 1.45" away (epoch offset), otype PM*.
   IDs: 2MASS J13133890-1938042, WISEA J131338.96-193804.5, Gaia DR2/DR3 3507313007364356608, RAVE J131338.9-193804. No HD/TYC name.
   Bibliography (3): RAVE DR5 (2017AJ....153...75K), RAVE DR6 II (2020AJ....160...83S), and Mizuki et al. 2024
   (2024AJ....167..275M), "Frequencies of Warm Debris Disks Based on Point Source Catalogs of Spitzer, WISE, and Gaia". That paper
   lists the star among its WISE IR-excess candidates (inferred from SIMBAD's link; the paper's table row was not read). Nothing
   on youth or binarity. A web search on all identifiers found no other papers. Nothing citing an Antigravity/agy audit was seen.
   RAVE DR6 (III/283): 2012-06-23, HRV 29.33 +/- 1.07 km/s. Morphology class 'n' (normal, w=0.98), second class 'e' (w=0.018).
   The star is not in the Zerjal+2017 RAVE active-star catalog (J/ApJ/835/61, empty 5" cone).
2. **Kinematics.** UVW = (+53.6, -4.9, +1.4) +/- (0.3, 0.4, 0.4) km/s (U toward the Galactic centre), |v| = 53.8 km/s.
   It is 41-96 km/s from every young moving group centre tested (bPMG, ABDMG, THA, COL, CAR, ARG, TWA, LCC, UCL, Octans, 32 Ori,
   Car-Near, Hyades, UMa). BANYAN Sigma (2026 MOCAdb models, 7697 hypotheses, with plx and RV): P(field) = 1.000.
   Best non-field: THEIA 6046 at 1.7e-8. Not a member of any young group. Its velocity is typical of an old thin-disk star.
3. **X-ray** (eROSITA-DE sky: de_sky = true, l = 310). eRASS1 Main and DR2 Main: no source within 60". The two nearest eRASS1
   sources are 334" and 438" away. eRODat upper limits at the position (0.2-2.3 keV): eRASS1 8.65e-14 cgs (145 s, 2 counts on a
   background of 0.86), eRASS:3 3.08e-14 (423 s). ROSAT 2RXS/BSC/FSC: nothing within 10'. Lbol = 0.110 Lsun (BC_G -0.257,
   A_G = 0) to 0.151 (A_G = 0.34); FLAME gives 0.147. Caveat: the eRASS:3 limit is only 0.01-0.15 dex below the -4.0 threshold,
   which is about the size of the ECF uncertainty for a coronal spectrum. It excludes a saturated young star (around -3) firmly,
   and log(Lx/Lbol) = -4.0 only marginally.
4. **GALEX.** NUV 21.82 +/- 0.09 (GII, 4452 s, 0.8"). No FUV detection. NUV - G = 9.32. Field stars (|d(BP-RP)| <= 0.15, within
   3 deg, 19 of 80 detected in GALEX) have median 8.88 and 5-95% range 7.72-9.56. The target is 0.52 mag redder than the field
   trend, so there is no NUV excess (no chromospheric UV activity). The field sample is biased toward detections, so toward bluer
   colours.
5. **TESS.** Sectors 10, 37, 64, 91 (TESScut). Products: SPOC 120 s and 20 s (S64), TESS-SPOC S10/37/64, QLP S10/37/64/91 (also
   eleanor-lite, TGLC, T16, TARS, not used). The 20-s cadence in S64 means a GI program requested it; which one was not checked.
   PDCSAP/KSPSAP/DET rms 0.7-3.7 ppt (white-noise dominated). The robust 0.5-d smoothed variability is below 1 ppt. SAP periods of
   7-12.6 d track sector systematics. No period repeats within 10% between sectors. A < 300 Myr K dwarf would spin with
   P < 9 d and spot amplitudes of several ppt or more. Flares: one 2-point candidate (QLP S91, BTJD 3786.76, 15 ppt, 4.6 sigma) at
   the start of an orbit segment where scattered light is strong. There are none in the 2-min data. Dips/eclipses: none.
   Gyro (MH08, a=0.407, b=0.325, n=0.566). B-V from BP-RP by interpolating Mamajek's dwarf table (K6V 1.53/1.24, K7V 1.70/1.34):
   1.27 observed, 1.13 de-reddened. P(300 Myr) = 9.5 / 8.9 d. MH08 is extrapolated past B-V 0.9.
6. **NEOWISE-R** within 3" (FREEZE cuts: qual_frame > 0, cc_flags 0000, saa_sep > 0, moon_masked 00): 182 of 263 exposures,
   22 visits. W1 mean 9.786, chi2_red 2.74, range 0.027, rms 0.007, slope +0.001 mag/yr. W2 mean 9.783, chi2_red 11.4,
   range 0.087, rms 0.020, slope +0.003 mag/yr (the high chi2 is a few-hundredths-mag systematic floor against 0.005-mag
   per-visit errors). VAR = false. AllWISE 2010 epochs minus NEOWISE mean: W1 +0.008, W2 +0.003 mag. No long-term trend.
7. **CMD.** 6000 Gaia DR3 field stars from IRSA (plx > 10, plx/err > 20, ruwe < 1.4, |b| > 20, BP-RP 1.2-2.0). Dwarf median
   at the target colour: M_G 7.350. The target sits at M_G 7.391, so 0.04 mag below the median. Pre-main sequence: no.
   FLAME age 1.47 Gyr is reported only (FREEZE: not used alone).

## A4 details
- RUWE 1.129 (< 1.4). ipd_frac_multi_peak 0 (<= 5). ipd_gof_harmonic_amplitude 0.009 (low). ipd_frac_odd_win 0.
  duplicated_source 0. non_single_star 0. astrometric_excess_noise 0.072 mas (sig 7.6; small, normal for G ~ 12.5).
- NSS: not in any of the 15 Gaia DR3 NSS tables (VizieR I/357, 5" cone). The ESA and ARI TAP services were down.
- Gaia RV: 28.96 +/- 0.65 km/s over 28 transits and 917 d. rv_chisq_pvalue 0.145 and rv_renormalised_gof 1.42, so not RV
  variable (Katz+2023 needs p <= 0.01 and gof > 4). rv_amplitude_robust is 13.4 km/s, which per-transit noise at this S/N
  (expected S/N 43) can explain. RAVE 2012 RV 29.33 +/- 1.07 matches (dRV 0.37 +/- 1.25 km/s over about 4 years).
- Gaia neighbours: none within 15" (so none within 5"). TESS: no eclipses.
- FREEZE BINARY_IR condition: Ks-W1 = 0.057 against a field median of 0.078 (sd 0.027, -0.5 sigma). W1-W2 = +0.018 against a
  field median of -0.076 (sd 0.043, +1.8 sigma). The field is 245 AllWISE stars within 4 deg with the same J-Ks. W1/W2 are not
  in excess, so a cool companion's photosphere cannot carry the W3/W4 excess. **BINARY_IR = no.**

## Net for the lane verdict
Neither A3 (YOUNG_DISK) nor A4 (BINARY_IR) explains the infrared excess. Every test points to an old (>~ 1 Gyr), inactive, single
thin-disk K5-K6 dwarf. The weakest link is the X-ray limit (log Lx/Lbol < -4.0 to -4.15, margin about 0.1 dex against the
threshold). If the excess survives Q1, A1 and A2, these results leave it to the UNEXPLAINED_EXCESS branch as far as A3/A4 go.
