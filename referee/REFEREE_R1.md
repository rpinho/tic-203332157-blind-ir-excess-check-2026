# REFEREE R1 (blind, clean-room): TIC 203332157

Scope: I read FREEZE, AMENDMENTS, RESULT_BLIND, COMPARISON, release/README, the results/ files and the key scripts.
I recomputed the target's E and Sig from results/target_scored.csv and the locus CSV, and the dust T and f from the SED excess fluxes.
I checked the Tractor fractions and the X-ray limit by hand.
Limits of this review: pandas and pytest are not installed, so I did **not** run the unit tests or re-derive the field p values. I only read the JSON and CSV.
I could not check the Antigravity audit or Torlakcik 2026, because neither is in the repo.
I made one network call, to the arXiv abstract of Mizuki+2024.

## What reproduces
- Target Ks−W3 = 9.842−8.291 = 1.551. Locus at BP−RP 1.587, interpolated, is 0.109. E3 = 1.435 and Sig3 = 1.4346/√(0.022²+0.021²+0.0356²) = 30.6. ✓
- The Legacy fractions reproduce: W3 1.9% (signed) / 5.3% (positive-only); W4 −36% / +58%. ✓
- The blackbody from the SED excess fluxes (10.8 and 21.7 mJy at 11.56 and 22.08 µm) gives T = 230 K (217–244 K at 1σ) and f = 0.0143. ✓
- The X-ray limit reproduces: 3.08e-14 cgs at 105.4 pc gives log Lx = 28.61, and with Lbol = 0.110 Lsun that is −4.01. ✓
- The locus is fair for a K5–K6 dwarf. At Ks 8.5–9, Ks−W3 has median 0.114 and scatter 0.04, with no outliers above 0.33.
- Matched controls are not cleaned of flagged or blended sources. That is correct, since they are meant to carry the same confusion as the target.

## Findings

### MAJOR

**M1. The headline "225–230 K, f ≈ 1.4%" rests on W4, which the text calls contested and says nothing depends on.**
- README says "No conclusion here rests on W4".
- But T and f come from a 2-point, 2-parameter fit (W3 and W4, zero degrees of freedom; the "chi2 0.90" is not a goodness of fit).
- W3 alone leaves T unconstrained. I get f = 0.047 (150 K), 0.024 (180 K), 0.015 (225 K), 0.012 (300 K) and 0.013 (400 K).
- If W4 is a blend or artifact (the frozen A1 read literally says ARTIFACT, A4), the T and f in the README, RESULT_BLIND and COMPARISON, and the comparison with BD+20 307 and the Moór systems, are unsupported.
- Fix: state that T and f are conditional on W4 being real, and give the W3-only range.

**M2. C2 is described as supporting the target's Sig, but it does not.**
- RESULT_BLIND says the target's W3 Sig (30.6) "sits within the positives' range (47–116 for the FGK disks)". It does not: 30.6 is below the lowest positive (47.3).
- All positives are extreme (E3 1.7–4.0 mag, Sig 47–116). They only show the pipeline flags enormous excesses.
- They say nothing about sensitivity or false-positive behaviour near the threshold, or about K dwarfs at Ks ~10.
- TWA 7 is flagged only by extrapolation (its W3 Sig is −0.3). EF Cha was dropped.
- AU Mic was listed in the FREEZE as a weak-excess case and was never scored (the row is empty).
- Pass/fail as frozen: PASS, 9/9 with data (8/8 without TWA 7). Disclosed honestly, but the "within range" sentence is false and the control is weak. Correct it.

**M3. The W3 "clean / on the star" call is overstated for sub-arcsecond contaminants.**
- The W3 excess is about 73% of the W3 flux. The 1.0″ W3−W1 centroid threshold therefore only detects a contaminant carrying that flux at ≳1.4″ from the star.
- Tractor's 12″ neighbour sum cannot see anything inside the star's own PSF component.
- C3 supports this limit. D and E, at ~1″, are barely flagged (1.16″ and 1.13″ against a 1.0″ threshold).
- The Legacy A2(i) test, the primary one, was never run on C3, so it is not validated on known blends. RESULT_BLIND says so under "Checks not done", but the verdict text does not carry it.
- The measured W3−W1 offset is 0.33″ at σ 0.064″ (about 5σ). It is below threshold and plausibly a band-to-band offset. It is never discussed as a possible hint of a close contaminant.
- README and RESULT_BLIND say "no test puts the W3 excess anywhere else" and "clean". Say instead: "no contaminant ≳1.4″ from the star; coincident ≲1″ sources are not excluded."
- README does mention ~0.5″, but that figure is too small given the centroid arithmetic.
- The FREEZE rule says a missing check downgrades the verdict to UNRESOLVED. Calling W3 UNEXPLAINED_EXCESS is defensible, but the missing unWISE centroids and C3 Legacy should be named next to the verdict, not only at the end.

**M4. The Legacy W4 evidence is presented more cleanly than the data allow.**
- The Tractor forced W4 of the star is 9922 nmgy against an AllWISE W4 of 6427 nmgy (AB). That is 154%.
- RESULT_BLIND quotes only the W3 ratio (107%). The W4 ratio is a strong sign that the forced W4 is unreliable here, and it should be disclosed.
- It actually supports the "noise" reading of the 9.2″ source, but it also means the signed (−36%) and positive-only (+58%) fractions are both computed from a deblend that does not conserve flux.
- "Contested" is fair. The literal frozen results are:
  - A1: ARTIFACT (w4sat > 0 and w4flg 17).
  - A2(i): BLEND under the positive-only reading.
  - Precedence puts ARTIFACT and BLEND ahead of UNEXPLAINED, so the literal frozen W4 verdict is ARTIFACT, not "contested".
- The amendments (A3, A4) were written after the outcome and soften this. Disclosure is honest, but the literal frozen W4 verdict should be stated as such, not just "contested".

**M5. Amendment and disclosure hygiene.**
- Several post-outcome or analysis-time choices are only in worker DEPARTURES.md files, not in AMENDMENTS.md, which is the file README points readers to:
  - the SED photosphere chosen as the lowest-χ² of 10 cases (4200/5.0, A = 0), rather than the frozen GSP-Phot grid point;
  - A = 0 adopted in the SED while the Sig statistic uses A_G = 0.34;
  - the 10% cross-sector rule for rotation, set after seeing the periods;
  - the use of the Tractor "signed" reading (this one is in A3).
- Effect on conclusions: small. The W3 E is insensitive to A_G (0.007 mag), and T and f move within the quoted ranges. But they should be in AMENDMENTS.
- A1 says the amendment was made "before any locus, Sig, control or p value was computed". The evidence cannot confirm this:
  - FREEZE.md (10:43) is the only commit before 17:08, so AMENDMENTS (mtime 15:19) is not independently time-stamped.
  - Imaging, SED, youth, field.py and positives.py are dated 10:50–11:25. locus_run.log is 11:31, so an earlier locus attempt evidently ran.
  - A hung attempt is plausible, but the A1 wording should say what was and was not computed in it.
- WORKER_BRIEF.md gave all workers the target's photometry and "large 12+22 µm excess" before analysis. That is consistent with FREEZE ("the only thing known is the identifier"). The "blind" label should therefore be read as blind to Antigravity, not to the catalog excess.
- Timeline and amendment honesty otherwise look good. A3, A4 and A5 are clearly labelled post-outcome, and the unreachable p rule is stated plainly, including the "NO_EXCESS by the letter" verdict.

**M6. Statements about other work are stronger than the evidence.**
- COMPARISON #1 heads "'Unpublished' is wrong" and says Antigravity "should not say the star is unflagged in the literature".
- The evidence is only a SIMBAD bibliography link to Mizuki+2024. The row was not read.
- Mizuki's abstract (checked) reports 373 W3 and 485 W4 "reliable excesses" from a statistical sample.
- A SIMBAD link only shows the star appears in the paper. It could be in the sample without an excess, or flagged and later excluded.
- RESULT_BLIND says "probably", but COMPARISON and README tone are firmer. Use "possibly, unverified" and do not instruct another group to change its README on that basis.
- Statements about Antigravity (0 CatWISE within 8.9″, 0 GALEX detections, 6,000 synthetic stars, P_chance 2e-8) and Torlakcik 2026 (arXiv:2609.12034, "does not appear in text or tables") cannot be checked from this repo. Mark them as unverified here.
- The P_chance criticism is fair: the response says it did not recompute and that the 10⁶ trial factor matters.

### MINOR
- **m1.** "Larger than every one of 500 matched field stars (same G, colour and sky region)". The 500 span up to 17.3°, so this is not the same sky region. p = 0.002 is the floor for N = 500, and the target is a post-hoc selected anomaly, so p is not a trial-corrected probability. The real separation is Sig 30.6 against a control maximum of 8.0, which is the better statement.
- **m2.** W4 controls: only 4.8% have a detection. Of those, 15/24 have Sig ≥ 3, so W4 "detections" among field K dwarfs are mostly confusion or noise. C1 is correctly reported as invalid. Say explicitly that the W4 p value says little because the control distribution is so heavily censored.
- **m3.** Youth wording: "old" in README, against "lower bound of a few hundred Myr" in RESULT_BLIND A3.
  - The tests have little power in the 0.1–0.7 Gyr range. The CMD criterion is lenient (0.5 mag), MH08 is extrapolated, and there is no lithium or Hα measurement.
  - The X-ray limit (−4.01 to −4.15) is a non-test of the frozen −4.0 threshold. The calculation is right, and the text admits it is marginal.
  - README says "rules out an active young star"; that is true of a saturated one only.
- **m4.** The locus sample is Ks 5.5–9.0 and the target is Ks 9.84. The locus median drifts upward with Ks (0.07 → 0.114), so the extrapolation is small and not worrying. State it.
- **m5.** The IRAC 5.8 µm check (16.1 mJy against a ~14 mJy photosphere) is at 5.8 µm, where the excess is small. It confirms astrometry on the star, not the 12–22 µm source. Do not list it as W3 blend evidence.
- **m6.** README says AllWISE flags "one W4 pixel" as saturated. The value is 0.4% of pixels (w4sat = 0.004); a pixel count is not given.
- **m7.** The Dyson reading "γ ≈ f" is reported as a number only. That is acceptable, since no technosignature is claimed.
- **m8.** The unit tests could not be run here (no pytest or pandas). The release repo should state the environment needed.

## Per-item answers
1. **Freeze and amendments:** FREEZE is committed (051c6d4a77) before the data. Amendments are disclosed. The missing items are in M5; none changes a conclusion in a hidden way, except that M1 (W4 dependence) is not stated.
2. **Statistic:** fair. The locus is representative; the locus width is dominated by the noise term, and Sig is large in any reasonable form. The field p values are as reported. See m1 and m2.
3. **Controls:** pass/fail is as frozen. C2 is not informative near threshold (M2). C3 passes only at the centroid level and only barely for D and E (M3).
4. **Blend:** W3 clean is justified for contaminants ≳1.4″ (M3). W4 "contested" is fair, and the frozen literal verdict is ARTIFACT (M4). I would not call W4 a blend. I would not call it clean either.
5. **Youth and binarity:** criteria applied as frozen. The X-ray limit is computed correctly and is marginal. The post-hoc rotation rule is disclosed, and the amplitude argument does not depend on it.
6. **SED:** the numbers reproduce. The photosphere choice is on optical and NIR only (good) but is not in AMENDMENTS. The T and f uncertainties are underestimated, since they come from a zero-dof fit conditional on W4 (M1). An unconstrained cold component is acknowledged.
7. **Wording:** see M2, M3, M6 and m1.

None of the findings is FATAL. The W3 statistical excess is robust. The physical interpretation (T, f, "on the star", "old") is more conditional than the text says, and those MAJOR items must be fixed or disclosed before release.

VERDICT: PASS
