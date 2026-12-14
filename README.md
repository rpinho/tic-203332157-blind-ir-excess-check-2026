# TIC 203332157: a blind check of its mid-infrared excess

DOI: [10.5281/zenodo.25213967](https://doi.org/10.5281/zenodo.25213967) (v1.0; all versions: 10.5281/zenodo.25213966)

The question: does the K dwarf TIC 203332157 (Gaia DR3 3507313007364356608, WISEA J131338.96-193804.5, 105 pc) really
have a 12 and 22 µm excess? If it does, is it a background source in the WISE beam, a WISE artifact, a young star with a
disk, or a companion? Another analysis reported an anomaly here. This one was run blind to it. It is a check of the
excess, not a search for technosignatures: warm dust and a partial Dyson sphere look the same in broadband photometry.

`FREEZE.md` fixed the tests, controls and thresholds before any data was fetched. Deviations are listed in
`AMENDMENTS.md` (A1–A7).

## What we found

**The 12 µm (W3) excess is real, and no contaminant farther than ~1.4″ from the star explains it.**
- Ks − W3 is 1.43 mag above the photospheric locus of 17,935 field dwarfs (30.6σ). The W3 flux is about 3.7 times the
  star's.
- 500 field stars of the same G and colour within 17° reach at most 8.0σ.
- No test puts the W3 excess anywhere else:
  - Legacy Surveys DR10 forced photometry gives the faint sources within 12″ only 2–5% of it.
  - The W3 centroid is 0.33″ from W1, below the 1.0″ threshold.
  - There is no Gaia or Pan-STARRS source within 12″ and no radio source within 10″.
- A source within ~1″ of the star would not be seen by these tests.
- 9 of 9 known warm-debris-disk stars with data pass the same test, though all of them have much larger excesses.

**The star is not young, as far as we can measure, and it looks single and quiet.**
- Its velocity is typical of an old disk star (BANYAN Σ field probability 1.000).
- The tests rule out a star younger than a few hundred Myr. They can't say much about ages between about 0.1 and 0.7 Gyr.
- It sits on the main sequence, with no TESS rotation period, flares or dips.
- eROSITA gives an X-ray limit of log Lx/Lbol < −4.0. That rules out a very active young star, but only just tests −4.0.
- GALEX shows no UV excess.
- Gaia shows no sign of a companion, and W1/W2 are photospheric.

**If the 22 µm excess is real, it looks like warm dust.** A blackbody through W3 and W4 gives 225–230 K and 1.4–1.5% of the
star's luminosity, which puts the grains at about 0.5 au. That fit has two points and two parameters. With W3 alone the
temperature is free and the fraction runs from about 1.2% to 5%. Old stars with ~1% warm dust are a known rare class
(BD+20 307 is the best-known example).

**The 22 µm (W4) excess is large, but by our own frozen rules it is not cleared.** AllWISE flags 0.4% of the star's W4
pixels as saturated, and our frozen artifact rule counts any such flag. One faint Legacy source 9.2″ away gets a W4 forced
flux equal to 58% of the excess. We think both are noise: the star is 6 magnitudes too faint to saturate W4, other nearby
faint sources get large negative W4 fluxes, Tractor's W4 for the star is 154% of the AllWISE value, and the W4 centroid
moves away from that source. Read as frozen, though, W4 is an artifact. The excess claim rests on W3; the dust temperature
and luminosity need W4.

**An independent analysis agrees.** Antigravity's audit (github.com/rpinho/tic-203332157-midir-excess-audit-2026,
doi:10.5281/zenodo.25192322) gets the same dust temperature and luminosity, the same kinematics and the same small W3/W4
offsets. Where we differ is in `COMPARISON.md`. The main difference is that the star may not be new to the
literature: SIMBAD lists it in Mizuki et al. (2024, AJ 167, 275), a statistical WISE warm-disk study. We could not read
their per-star table, so whether it is one of their excess stars is unverified.

## What this is and isn't

- **It is not peer-reviewed.** An AI referee checked it in a clean room; its reports (two rounds, both PASS) and our responses are in `referee/`.
- Our own frozen rule could not be met. It asked for p < 0.01 against matched stars within 5°, but there are only 46 of
  them, so p can't go below 0.021. The 500-star comparison was added after we saw this (`AMENDMENTS.md` A5).
- A dusty galaxy within about 1″ of the star is not excluded by any data here. The measured W3−W1 offset (0.33″) is
  below our threshold and may be a band-to-band shift in this WISE tile, but it is not explained. Sub-arcsecond 10–20 µm imaging
  (JWST/MIRI or VLT/VISIR) would settle it, and an N-band spectrum would show whether there is silicate dust.
- Nothing here points to technology. A close published analogue is Torlakcik (2026, arXiv:2609.12034).

## Files

- `RESULT_BLIND.md`: the blind result. `COMPARISON.md`: against Antigravity's audit and the published work.
- `FREEZE.md`: the plan. `AMENDMENTS.md`: service fallbacks (A1, with a clarification, and A2), two rule readings (A3, A4), the wider control set
  (A5), SED and rotation choices made during the analysis (A6, A7).
- `src/`: code. `locus.py`, `field.py`, `field_wide.py`, `positives.py` and `legacy_blend.py` are the main test;
  `imaging_*`, `youth_*` and `sed_*` are the blend, youth and SED checks. `tests/`: unit tests.
- `results/`: outputs, with per-check summaries in `results/imaging/`, `results/youth/` and `results/sed/`.
  `figures/`: plots.
- `data/`: target rows, the locus sample, Legacy DR10 rows and the youth inputs. The AllWISE image tiles and BT-Settl
  spectra (~760 MB) are not included; `src/imaging_fetch.py` and `src/sed_pull_svo.sh` download them.
- Python 3.12 with `requirements.txt`; run from the repository root. `python -m pytest tests` runs offline. The other
  scripts query IRSA, MAST, NOIRLab Data Lab, SVO and the CfA SIMBAD/VizieR mirrors.

## Credits

AI agents (Claude) did the analysis; I directed it. Data: Gaia DR3 (ESA), 2MASS, AllWISE, CatWISE2020 and NEOWISE (IRSA),
Legacy Surveys DR10 (NOIRLab Data Lab), Pan-STARRS, TESS and GALEX (MAST), Spitzer, eROSITA DR1/DR2, SIMBAD and VizieR
(CfA mirrors), BT-Settl models (SVO). License: CC-BY-4.0.
