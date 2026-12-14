# RESULT_BLIND: TIC 203332157 mid-infrared excess (alien_tic203332157_blind_1214)

Frozen 2026-12-14, before anything from Antigravity's audit, its handoff, or other people's notes on this star was read.
FREEZE.md was committed at 051c6d4a77 before any data were pulled. Departures are listed in AMENDMENTS.md (A1–A5) and in the workers'
results/*/DEPARTURES.md.

## Answer in one paragraph
TIC 203332157 (Gaia DR3 3507313007364356608; a single K5–K6 dwarf at 105 pc, b = +43°) has a large, clean 12 µm excess.
- **Size:** Ks−W3 is 1.43 mag above the photospheric locus (Sig3 = 30.6), so the W3 flux is about 3.7 times the photosphere.
- **Rank:** the excess is above all 46 frozen matched-field stars and all 500 stars in the post-outcome wide field.
- **Blend and artifact tests:** none of the frozen tests attributes the W3 excess to another source or an artifact.
- **Youth:** not young by any frozen test (kinematics, X-ray, UV, rotation, CMD, variability).
- **Binarity:** no sign of a companion, and W1/W2 are photospheric.

The physical reading is warm dust: a single blackbody at T ≈ 225–230 K with f = L_IR/L* ≈ 0.014–0.015, at about 0.5 au. That is the
rare class of ~1% warm dust around a mature star.

Two things limit the claim:
1. **The frozen Q1 rule is unreachable.** It needs p < 0.01 against matched-field stars, but only 46 exist within the frozen 5° limit,
   so p ≥ 1/47 and no star can pass. The rule passes only with a wider field added after the outcome was seen.
2. **W4 is contested.** One reading of the frozen artifact flag and one reading of the frozen Legacy blend rule each flag it.

Verdict, W3: **UNEXPLAINED_EXCESS** (natural warm dust is the default reading). By the letter of the FREEZE: NO_EXCESS, because the
p threshold cannot be met (A5). W4: contested. Nothing here is a technosignature. A partial Dyson sphere would show γ ≈ 0.014 at
~225 K, and broadband photometry cannot tell that from dust.

## Q1: is there an excess? (FREEZE primary statistic)
Reference locus: 20,000 Gaia DR3 × AllWISE × 2MASS stars from seeded random 5° cones at |b| > 20° (AMENDMENT A1), 17,935 of them
dwarfs. At BP−RP 1.59 the W3 locus is Ks−W3 = 0.110 ± 0.036, and the W4 locus is Ks−W4 = 0.145–0.22 ± 0.07–0.09.

| | W3 (12 µm) | W4 (22 µm) |
|---|---|---|
| AllWISE (ph_qual A, cc_flags 0) | 8.291 ± 0.021 (S/N 50.7) | 6.360 ± 0.050 (S/N 21.7) |
| Ks − W observed | 1.551 | 3.482 |
| E (above locus, A_G = 0.34 de-reddening per FREEZE) | 1.435 mag | 3.286 mag |
| Sig | **30.6** | **34.6** |
| Frozen field (5°, N = 46): controls ≥ target / p | 0 / 0.021 → rule NOT MET (p floor 0.021) | 0 / 0.021 → NOT MET |
| C1 null, frozen field (Sig ≥ 3 rate, must be ≤ 2%) | 0/46: valid | 2/46 (4.3%): not valid (only 4 of 46 detected in W4) |
| Post-outcome wide field (A5; nearest 500, ≤ 17.3°): controls ≥ target / p | 0 / **0.002** → rule met | 0 / 0.002 → rule met (p only) |
| C1 null, wide field | 6/500 = 1.2%: valid; max control Sig 8.0 | 15/500 = 3.0%: not valid; W4 is detected in only 4.8% of controls, max control Sig 14.1 |

**C2 positives:** 9/9 known warm-disk stars that have data are flagged (Sig 6–116). EF Cha has no AllWISE/2MASS match and was dropped.
- TWA 7 is redder than the locus covers, so its W4 flag (Sig4 = 6.4) is an extrapolation; without it the pass is 8/8.
- PASS (needs ≥ 80%).
- The target's W3 Sig (30.6) sits within the positives' range (47–116 for the FGK disks), and its W4 Sig (34.6) is comparable to theirs.

Figure: figures/field_controls.png. Files: results/field_result.json, results/field_wide_result.json, results/c2_positives.csv,
results/target_scored.csv.

## Q2: which explanation survives

### A1: WISE artifact
- **W3: clean.**
  - Flags: cc_flags 0000, w3sat 0, w3flg 0, nb 1, na 0, moon_lev 1.
  - No source with W1 < 6 within 1′; the star itself is the brightest within 60″.
  - Background RMS in a 1–3′ annulus is 1.06× the field median (threshold 2×).
  - A point source sits on the W1 position.
- **W4:** background ratio 0.99 and a point source on the star. However w4sat = 0.004 and w4flg = 17 (saturated pixel in the aperture
  plus source confusion). Real W4 saturation starts near 0 mag, and the AllWISE supplement attributes such flags in faint sources to
  particle hits, so physically this is not saturation. Read literally, the frozen A1 calls W4 ARTIFACT (AMENDMENT A4).
- Files: results/imaging/SUMMARY.md, centroids_A1.json.

### A2: blend
**(i) Legacy Surveys DR10 Tractor** (Data Lab, retrieved after ~2 h of service errors; results/legacy_blend.json). Six other
sources lie within 13.5″, all faint (r = 23.6–24.7).
- The only non-PSF source (REX) is 13.5″ away, outside the 12″ limit.
- **W3:** the neighbours within 12″ hold 1.9% (signed) or 5.3% (positive-only) of the measured excess. Clean under both readings.
  Tractor's forced W3 for the star (4400 nmgy, S/N 151) is 107% of the AllWISE W3, so Tractor keeps the whole excess on the star.
- **W4:** the signed sum is −36% of the excess (clean). The positive-only sum is +58%, which crosses the 50% threshold.
  - The positive-only figure comes almost entirely from an r = 23.8 PSF source 9.2″ NW with forced W4 S/N 7.0 but W3 S/N 2.0.
  - Taken at face value, that source would need W3−W4 > 5.9 mag, which no known galaxy population reaches.
  - Other neighbours get forced W4 at −5.7σ and −4.4σ, so the forced-W4 errors next to this bright star are clearly underestimated.
  - The AllWISE W4 centroid sits 0.19″ from the W1 position, pointing E and away from that source. A real neighbour carrying 58% of
    the W4 flux at 9.2″ would pull it by several arcseconds toward the NW.
  - The ambiguity in the rule's wording is noted in AMENDMENT A3, and W4 is left contested.

**(ii) Centroids** (AllWISE Atlas): W3−W1 = 0.33″ (σ 0.06″, threshold 1.0″); W4−W1 = 0.19″ (σ 0.28″, threshold 2.0″). Not
BLEND_SUSPECT. unWISE was unavailable.

**(iii) Higher resolution:**
- Spitzer IRAC 5.8 µm (2005) shows a single PSF 0.3″ from the star, at 16.1 mJy against a K5V photosphere of ~14 mJy.
- MIPS 24, AKARI, IRAS and Herschel have no coverage or no detection, consistent with their survey limits.
- Nothing resolves 12–24 µm better than WISE.

**(iv) Radio:** nothing within 10″ in NVSS, VLASS or RACS-low. FIRST does not cover this declination.

Also:
- Gaia shows no other source within 15″, and the PS1 stack shows none within 12″.
- The only other CatWISE entry within 12″ is a diffraction-spike artifact (flag D, no AllWISE match, absent in IRAC 3.6 µm).

**C3, known blends (Hephaistos D, E, G):** the centroid test calls all three BLEND_SUSPECT in W3.
- G: 5.96″ offset, onto its radio AGN. A substitute forced fit gives 79% of the W3 flux to the AGN.
- D and E: 1.16″ and 1.13″, barely over the 1.0″ threshold.
- The method detects real blends, although the D/E margins are thin.
- Their Legacy Tractor rows were not rerun after the service came back, so A2(i) on C3 is still open.

### A3: young or mis-aged: no criterion fires (results/youth/SUMMARY.md)
| Criterion | Measurement | Fires? |
|---|---|---|
| SIMBAD type or young association | Type PM\*; no membership; 3 references (RAVE DR5, RAVE DR6, Mizuki et al. 2024 WISE warm-disk statistics) | no |
| Kinematics (not frozen; supporting) | UVW = (+53.6, −4.9, +1.4) km/s, 41–96 km/s from every young moving group; BANYAN Σ P(field) = 1.000 | n/a |
| X-ray log(Lx/Lbol) > −4.0 | eROSITA-DE sky, not detected; eRASS:3 limit < −4.01 (A_G = 0) to < −4.15. **Marginal**: within the flux-conversion uncertainty of −4.0, but it rules out a saturated young star (~−3) firmly | no (marginal) |
| Gyrochronology age < 300 Myr | No consistent TESS rotation period in sectors 10, 37, 64, 91; amplitude ≤ 0.6 ppt. A < 300 Myr K5 would rotate in < 9 d with larger spots. The 10% cross-sector consistency rule was set after seeing the data (disclosed) | no |
| CMD > 0.5 mag above the main sequence | −0.04 mag (on the main sequence) | no |
| NEOWISE variability / TESS dips | W1 χ²_red 2.7, range 0.027 mag; W2 χ²_red 11.4, range 0.087 mag (VAR needs both χ² > 5 and range > 0.2); no dips | no |
| GALEX NUV (supporting) | 0.5 mag redder than field stars of the same colour, so no chromospheric excess | n/a |

The Gaia FLAME age is 1.5 Gyr (reported only; it is not valid as a sole age). Taken together the evidence points to an old
thin-disk field star. The age is a lower bound of a few hundred Myr, not a measured value.

### A4: binarity: no
- Gaia: RUWE 1.129, ipd_frac_multi_peak 0, duplicated_source 0, non_single_star 0. The star is in none of the 15 Gaia NSS tables
  (VizieR mirror).
- RV: Gaia shows no RV variability (p = 0.145), and RAVE 2012 agrees within 0.4 km/s.
- No Gaia neighbour and no eclipses.
- W1/W2 are photospheric and there is no dust at ≥ 700 K, so the BINARY_IR rule fails.

## Physical SED (secondary; reported, not used for the decision; results/sed/SUMMARY.md)
**Photosphere:** the literal FREEZE grid point (BT-Settl-CIFIST 4400/4.5/0.0) fits the optical and near-IR badly (χ² = 211 over
6 bands). The best of 10 cases, chosen on optical/NIR only, is 4200 K / logg 5.0 / A = 0 (χ² = 2.9 over 8 bands). A = 0 is adopted
because GSP-Phot A_G = 0.34 exceeds the whole Galactic column on this sightline.

**Star:** L* = 0.115 L☉, R* = 0.64 R☉. Observed/photosphere ratios: W1 0.975, W2 1.016, W3 3.6 (15.7σ), W4 20.8 (13.6σ).

**Dust fit:**
- Single blackbody: T = 225 K (220–235); f = 0.0142.
- Monte Carlo over the photometric errors and Teff 4200–4400: T = 230 [220, 245] K, f = 0.0150 [0.0139, 0.0161].
- Blackbody grains would sit at about 0.52 au.
- Modified blackbody (β = 1): 180 K, f = 0.0129.
- A two-temperature fit is not supported.
- Across all photosphere and extinction cases: 210–235 K, f = 0.0098–0.0160.

Cold dust is unconstrained: f is a lower bound on the total. Among known extreme debris disks this sits at the low-f end, close to
HD 145263 and HD 113766, which are young. A mature host makes it more like BD+20 307.

## Prior literature found during the blind phase
SIMBAD links the star to Mizuki et al. 2024 (AJ 167, 275; arXiv:2404.03907), a statistical WISE/Spitzer warm-debris-disk frequency
study.
- Their method is photosphere fits and χ̄ ≥ 3 thresholds, with contamination treated statistically. Their paper describes no image,
  blend or centroid vetting.
- Their per-star table was not reachable. The SIMBAD link implies the star is among their WISE excess stars, so **the catalog-level
  excess is probably already published**.
- What this lane adds is the per-object vetting: matched-field ranking, Legacy DR10 forced photometry, centroids, youth and binarity.

## What would change this result
- A Legacy DR10 image look, or JWST/MIRI or ground N-band imaging, that resolves the 12 µm source off the star would make it a BLEND.
- A detected rotation period under ~9 d, lithium, or an X-ray detection above log(Lx/Lbol) = −4 would make it YOUNG_DISK.
- A mid-IR spectrum (silicate feature) would confirm dust. Changes in the W3/W4 flux would point to recent collisions. NEOWISE does not
  cover W3/W4, so their variability is unmeasured here.

## Checks not done
- unWISE centroids (service down).
- Legacy A2(i) for Hephaistos D/E/G.
- Gaia XP synthetic photometry.
- ASAS-SN/ZTF long-term light curves.
- The Mizuki et al. per-star row.

## Errata after referee R1 (added 2026-12-14; the text above is left as frozen)
The referee report is in `referee/REFEREE_R1.md`; the responses are in `referee/REFEREE_R1_RESPONSE.md`.
- **C2, false sentence.** "The target's W3 Sig (30.6) sits within the positives' range (47–116)" is wrong: 30.6 is below the
  lowest positive, 47.3. The positives are all extreme (E3 1.7–4.0 mag), so C2 shows only that the pipeline flags very large
  excesses. It says nothing about behaviour near the threshold, or about K dwarfs at Ks ~10. AU Mic, listed in the FREEZE as a
  weak case, got no score (no AllWISE/2MASS row was attached).
- **T_dust and f depend on W4.** The blackbody fit uses only two points, W3 and W4, so it has zero degrees of freedom.
  - With W3 alone T is unconstrained: f ≈ 0.047, 0.024, 0.015, 0.012 and 0.013 at T = 150, 180, 225, 300 and 400 K (referee's
    numbers).
  - Every T and f quoted above is conditional on W4 being real. The comparison with BD+20 307 and the Moór et al. systems is too.
- **"On the star" holds only beyond ~1.4″.** The W3 excess is ~73% of the W3 flux, so the 1.0″ centroid threshold detects a
  contaminant carrying it only at ≳1.4″. Tractor neighbour sums cannot see a source inside the star's own PSF fit.
  - The measured W3−W1 offset of 0.33″ (≈5σ, below threshold) is unexplained. It is consistent with a band-to-band systematic in
    this AllWISE tile: Antigravity's RESULTS.md (github.com/rpinho/tic-203332157-midir-excess-audit-2026) reports a mean W3−W1
    offset of 0.330″ toward the SE on three excess-free stars in tile 1984m197_ac51. That is not reproduced here. It is
    also consistent with a faint close contaminant.
  - Coincident sources within ~1″ are not excluded.
  - Checks missing next to the W3 verdict: unWISE centroids, and Legacy A2(i) on the known blends (C3).
- **Literal W4 verdict.** By the frozen precedence W4 is **ARTIFACT**: A1 read literally, with w4sat = 0.004 (0.4% of W4 pixels)
  and w4flg = 17, and ARTIFACT takes precedence over BLEND. "Contested" is our post-outcome reading (A3, A4).
  - Tractor's forced W4 for the star is 9922 nmgy, 154% of AllWISE's 6427 nmgy. Its W4 deblend does not conserve flux here, so the
    signed and positive-only fractions are both unreliable.
- **Field statements.** The 500 controls reach 17.3°, so they do not share the target's sky region. p = 0.002 is the floor for
  N = 500 and carries no trial correction for a target picked because it is unusual. The plainer statement: the target's W3 Sig
  is 30.6 and the highest control's is 8.0.
  - In W4 only 4.8% of controls are detected, so the W4 p value says little.
- **Youth.** "Old" overstates it. The tests rule out a young (≲ a few hundred Myr), active star. They have little power at 0.1–0.7 Gyr
  (no lithium or Hα, MH08 extrapolated). The X-ray limit only marginally tests the −4.0 threshold.
- **Locus extrapolation.** The locus sample spans Ks 5.5–9.0 and the target is at Ks 9.84. The locus median drifts by +0.04 mag
  over that range, which is negligible against E3 = 1.43.
- **IRAC 5.8 µm** confirms the star's position, not the 12–22 µm source. It is not W3 blend evidence.
- **Mizuki et al. 2024.** SIMBAD's link shows only that the star appears in the paper; whether it is one of their excess stars is
  unverified. "Probably already published" should read "possibly; unverified".
- **Blindness.** The workers were given the target's catalog photometry, including the size of the excess. The analysis was blind
  to Antigravity's audit, not to the catalog excess.
