# imaging worker: FREEZE A1, A2 on TIC 203332157 and C3 (Hephaistos D, E, G)

2026-12-14. Scripts: src/imaging_fetch.py, src/imaging_catalogs.py, src/imaging_analyze.py (A1 + A2(ii)),
src/imaging_forcedfit.py (A2(i) substitute), src/imaging_ps1.py, src/imaging_spitzer.py (A2(iii)), src/imaging_fetch_ps1img.py,
src/imaging_figure.py. Raw outputs: results/imaging/*.json. Figures: figures/imaging_TIC203332157.png,
figures/imaging_hephaistos_DEG.png. Departures: DEPARTURES.md (Legacy DR10 and unWISE were down all session).

## Verdict table (TIC 203332157)

| Test | Result | FREEZE verdict |
|---|---|---|
| A1 catalog flags | cc_flags 0000, nb 1, na 0, ext_flg 0, moon_lev 1111, w3sat 0, w3flg 0, **w4sat 0.004, w4flg 17** | W3 clean; **W4: see note** |
| A1 W1 < 6 within 1' | none (brightest of 16 AllWISE sources within 60" is the star, W1 9.785) | clean |
| A1 background RMS | W3 ratio 1.06, W4 ratio 0.99 vs median of 20 field positions; point source at W1 position (peak 109x / 32x RMS) | clean |
| A2(i) Legacy DR10 Tractor | services down (NERSC 503/504, Data Lab JDBC error) | **no coverage** |
| A2(i) PS1 DR2 stack within 12" | only the star | clean (shallow) |
| A2(i) substitute forced fit | 4.0% W3 / 5.1% W4 flux to the only neighbour (a CatWISE diffraction-spike artefact), ~6% / ~5% of the excess | would be clean (<50%) |
| A2(ii) centroids (Atlas) | W3-W1 0.33" (thr 1.0"), W4-W1 0.19" (thr 2.0") | clean |
| A2(iii) higher resolution | IRAC 5.8 um only: single PSF on the star, 0.30" off; no MIPS/AKARI/Herschel/IRAS | clean, partial coverage |
| A2(iv) radio within 10" | none in NVSS, VLASS QL ep1, RACS-low; FIRST does not cover dec -19.6 | clean |

**Net imaging result for the target:** no ARTIFACT from the W3 flag and background tests, no BLEND, no BLEND_SUSPECT. A2(i) as
frozen (Legacy Tractor) is a missing check, so a verdict that would otherwise be UNEXPLAINED_EXCESS is UNRESOLVED (missing
piece: Legacy DR10 Tractor) until it is rerun.

**W4 flag note (for the lead; not settled here).** A1 lists "w3/w4 saturation" as an ARTIFACT flag. The literal catalog value is
w4sat = 0.004 and w4flg = 17 = 16 (one or more saturated pixels in the aperture) + 1 (source confusion: another source in
the aperture), per AllWISE Explanatory Supplement sec. 2.1a. The supplement puts W4 point-source saturation near W4 ~ 0 mag and
says fainter sources get flagged pixels from charged-particle strikes. At W4 = 6.36 this is 0.4% of pixels and is not real
saturation. The literal rule therefore flags W4 and the physical reading does not. W3 has no flag (w3sat 0, w3flg 0, cc_flags 0),
so the W3 excess stands either way. moon_lev 1 (on a 0-9 scale) means few moon-affected frames. FREEZE gives no threshold for
it; I judge it negligible.

## A1: WISE artefact (details)
- AllWISE J131338.96-193804.5 (0.59" from Gaia 2016 position; W1 centroid 0.07" from the star at the WISE epoch): W3 8.291(21)
  snr 50.7 rchi2 1.00; W4 6.360(50) snr 21.7 rchi2 1.14; ph_qual AAAA.
- Background RMS (Atlas tile 1984m197_ac51, 1-3' annulus, 1.4826*MAD): W3 0.507 vs field median 0.478 DN (ratio 1.06; clipped-std
  ratio 1.04). W4 0.0446 vs 0.0450 (ratio 0.99; 0.98). The "structured" threshold is > 2. A point source sits at the W1 position
  in both bands. The ARTIFACT image criterion is not met.

## A2(i): blends
- Gaia DR3: no other source within 15". PS1 DR2 stack (primaryDetection=1) within 12": only the star (two stack rows for it).
  The PS1 mean-object table has 15 other entries, all with nDetections 1-3 and qualityFlag 32-37. They are single-epoch
  spurious detections around a G=12.5 star and none appears in the stack.
- CatWISE2020 within 12": the star (0.12") and J131339.59-193807.9 at 8.9" (W1 15.30, W2 15.36). That entry has ab_flags "D0"
  (W1 diffraction spike), no AllWISE match (n_aw 0), and is absent from Spitzer IRAC 3.6 um in 2005 (coverage 1, peak S/N 0.9,
  where a real W1=15.3 source of ~0.23 mJy would be detected at S/N ~30). It is a spike artefact of the star, not a blend.
- Substitute forced fit (Atlas images, star + CatWISE sources at fixed positions, shared Gaussian PSF): the fraction of flux in
  the 8.9" component is W1 1.2%, W2 0.4%, W3 4.0%, W4 5.1%. Against an approximate K5V photosphere this is 0.6 of 11.1 mJy
  excess (W3) and 1.2 of 22.7 mJy (W4), about 5-6%, far below the 50% rule. The frozen non-PSF clause needs Legacy morphology.
  PS1 shows no galaxy, but PS1 is not the frozen test.
- Star's Tractor forced W3/W4 vs AllWISE: not available (DR10 down). The Gaussian-fit magnitudes are uncalibrated (they miss
  the PSF wings) and are not a substitute.

## A2(ii): centroids (AllWISE Atlas; flux-weighted iterative, radius 9" W1/W3 and 15" W4; Gaussian fit secondary)
| object | W3-W1 (E,N) | sigma / thr | W4-W1 (E,N) | sigma / thr | Gauss W3 / W4 | verdict |
|---|---|---|---|---|---|---|
| TIC 203332157 | 0.33" (0.16,-0.29) | 0.064 / 1.0" | 0.19" (0.18,0.04) | 0.28 / 2.0" | 0.39 / 0.30" | clean |
| Heph D | 1.16" (1.10,0.36) | 0.31 / 1.0" | 3.44" (1.48,3.11) | 1.25 / 3.75" | 1.15 / 3.78" | BLEND_SUSPECT (W3, marginal) |
| Heph E | 1.13" (-0.74,0.85) | 0.32 / 1.0" | 2.57" (2.54,-0.33) | 1.67 / 5.0" | 1.44 / 2.24" | BLEND_SUSPECT (W3, marginal) |
| Heph G | 5.96" (5.92,-0.70) | 0.65 / 1.95" | 2.03" (1.95,0.53) | 1.71 / 5.14" | 6.08 / 4.51" | BLEND_SUSPECT (W3) |

The target's W1, W3 and W4 centroids are 0.07", 0.39" and 0.18" from Gaia propagated to the band mean epochs (2010.5/2010.3).
unWISE images were unavailable.

## A2(iii): higher-resolution IR
- Spitzer SEIP (AOR 10895872, 2005-07-12): only IRAC 5.8 um covers the star. It shows one PSF (FWHM 2.2"), centroid 0.31" from
  the star's 2005.5 position, 16.1 mJy (r=3.6", aperture-corrected; a K5V photosphere is ~14 mJy). No other >5 sigma peak within
  12". IRAC 3.6 um has a zero-coverage core pixel (mask or edge). IRAC 4.5/8.0 um and MIPS 24 are off the field. The SEIP source
  list has no entry on the star.
- AKARI IRC (30") and FIS (60"): no source. That is expected: the 9/18 um limits are ~50/90 mJy against 15/24 mJy here.
  IRAS PSC/FSC (2'): none. Herschel PACS/SPIRE point-source catalogs: none, and IRSA CAOM has no Herschel imaging here.
- Verdict: the only resolved IR image (5.8 um) peaks on the star. There is no 12-24 um coverage better than WISE.

## A2(iv): radio (VizieR via vizier.cfa.harvard.edu; the unistra host failed)
NVSS (VIII/65), FIRST (VIII/92; no coverage at dec -19.6), VLASS QL ep1 (J/ApJS/255/30), RACS-low (J/other/PASA/38.58): nothing
within 10" of the target. Positive check: the same queries return Heph G's AGN (NVSS 33.9 mJy at 5.1", FIRST 31.8 mJy at 6.4",
VLASS 25.5 mJy at 6.4", RACS 46.4 mJy at 6.2"). Heph D and E: no radio within 10". Clean for the target.

## C3: Hephaistos D, E, G (A2(i)-(ii))
- A2(ii): **all three are BLEND_SUSPECT in W3**, so the centroid test fires on all three known blends. D and E only just pass the
  threshold (1.16" and 1.13" vs 1.0"). Their contaminating galaxies are ~1" from the star (per the lit notes), so the shift is
  small. G's W3 centroid lands on the VLASS AGN.
- A2(i) substitute: G puts 79% of its W3 flux on the CatWISE source with AGN colours (J233532.84-000424.5, W1-W2 1.58, 6.1"
  away, on the radio source), so it would be BLEND. D (0%) and E (10% W3 / 18% W4, to a 9.4" source) are not resolved: their
  ~1" galaxies are inside the WISE PSF and missing from CatWISE and PS1. Only Legacy DR10 (Tractor REX/EXP at ~1") could catch
  them, and it was unavailable. The W4 fits for these three hit the FWHM bound and are unreliable (W4 S/N 3.5-4.8).
- PS1 stack: no extended source within 12" for D, E or G. Their galaxies are below PS1 depth.

## To do when services return
Rerun A2(i) with the Legacy DR10 south Tractor catalog at the target and the three Hephaistos positions: types, grz, forced
flux_w1..w4 with ivar S/N, and the 50% / non-PSF rule. Optionally rerun A2(ii) on unWISE.
