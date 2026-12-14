# COMPARISON: this blind check vs Antigravity's audit vs published work

Statements here about Antigravity's audit were checked against its repository on this machine
(agy_swarm_1213/alien_tic_203332157_audit), and statements about Torlakcik 2026 against arXiv:2609.12034. Neither is included in
this repository, so a reader can verify them only at those sources.

Written after RESULT_BLIND.md was committed (2a9bf33d11, sha256 dde8a739…). Only then did I read Antigravity's audit
(agy_swarm_1213/alien_tic_203332157_audit: FREEZE, RESULTS, STATUS, LAUNCH_FACTS, REFEREE R1/R2; released as
github.com/rpinho/tic-203332157-midir-excess-audit-2026, doi:10.5281/zenodo.25192322). I also read the orchestrator's prior-art
note (mh370_rereview_1214/prior_art/alien_open_leads.md §3a) after the freeze.

## Where the two audits agree (independent pipelines, same answer)
| Quantity | This lane (blind) | Antigravity |
|---|---|---|
| AllWISE photometry and quality | W3 8.291, W4 6.360, AAAA, cc 0000, nb 1 | same catalog row |
| Excess significance | Sig3 30.6, Sig4 34.6 against an empirical locus; SED ratios W3 3.6× (15.7σ), W4 20.8× (13.6σ) | 18.4σ / 17.0σ (A1); 26.2σ / 20.7σ (A2) |
| T_dust, f = L_IR/L* | 225–230 K, 0.014–0.015 (A = 0); 210–235 K, 0.010–0.016 over all cases | 220–229 K, 0.011 (A_V = 0.5); ~0.014 at A_V = 0 |
| Kinematics | UVW (+53.6, −4.9, +1.4), BANYAN Σ P(field) = 1.000 | same UVW; P_YMG = 2.8e-64 |
| CMD | 0.04 mag below the MS (A = 0) | 0.08 mag above (de-reddened); both on the MS |
| Multiplicity | RUWE 1.129, NSS none, RV constant (Gaia p = 0.145; RAVE agrees) | same |
| TESS rotation | none coherent in S10/37/64/91 (≤ 0.6 ppt) | none (LS power 0.008 in S64) |
| W3/W4 centroids vs W1 | 0.33″ / 0.19″ (flux-weighted, Atlas) | 0.41″ / 0.44″ raw, 0.09″ / 0.21″ after same-tile calibration |

Both pipelines, run independently, reach the same physical picture: a K5–K6 field dwarf at 105 pc, not young and apparently
single. If the W4 excess is real, ~1.1–1.5% of its luminosity is re-emitted at ~225 K. Neither finds a youth or binary
explanation. For W3, neither finds an artifact or a blend farther than ~1.4″ from the star. W4 is ARTIFACT under my literal
frozen A1 rule (see below). All T and f values in this file need W4: with W3 alone the temperature is free and f is about
1.2–5%.

## Where they differ, and which is right
1. **"Unpublished" may be wrong.**
   - Antigravity, and the orchestrator's prior-art note, call the star unpublished. The note says "SIMBAD not checked".
   - SIMBAD (CfA mirror) lists the star in the bibliography of Mizuki et al. 2024, AJ 167, 275 (arXiv:2404.03907), a statistical
     Gaia/WISE/Spitzer warm-debris-disk frequency study. Their per-star table was not reachable. A SIMBAD link shows only that the
     star appears in the paper, so whether it is one of their 373 W3 / 485 W4 excess stars is unverified.
   - If it is, the catalog-level excess is already in the literature, and both audits add per-object vetting, not discovery.
   - The Mizuki table should be checked before anyone calls the star new.
2. **Legacy DR10 Tractor: we have it, they did not.**
   - Antigravity had only the optical cutout JPEG (`UNAVAILABLE_OPTICAL_CUTOUT_ONLY`). I got the Tractor rows through Data Lab
     after ~2 h of outages.
   - W3: neighbours within 12″ hold 2–5% of the excess. Tractor cannot see a source inside the star's own PSF component, so
     this clears only resolved neighbours.
   - W4 is new information. An r = 23.8 PSF source 9.2″ NW gets forced W4 S/N 7.0 (but W3 S/N 2.0), and the positive-only sum of
     neighbour W4 flux is 58% of the excess. Other neighbours get −5.7σ and −4.4σ, and the W4 centroid points away from that source,
     so I read it as deblending noise next to a bright W4 source. Tractor's W4 for the star is also 154% of AllWISE's, so its
     W4 deblend is unreliable here. By my frozen rules, read literally, W4 is ARTIFACT (A1 saturation flag), and the
     positive-only Tractor reading would make it BLEND as well.
   - Antigravity's "0 CatWISE within 8.9″" also misses a CatWISE entry at exactly 8.9″. It is a W1 diffraction-spike artifact
     (flag D, no AllWISE match, absent in IRAC 3.6 µm), so it changes nothing, but the statement is inaccurate.
3. **GALEX.**
   - Antigravity reports 0 GALEX detections within 30″ and has no GALEX file in its data manifest.
   - The star is detected in a deep GII tile: NUV 21.82 ± 0.09, 4452 s, 0.8″ away. It is 0.5 mag redder in NUV − G than field stars
     of its colour, so it is inactive.
   - The conclusion (no UV youth) is the same, but "0 detections" is a query-depth artifact, not an absence.
4. **X-ray.**
   - Antigravity's youth rule includes log(Lx/Lbol) > −4 but reports no X-ray measurement.
   - This lane has an eROSITA eRASS:3 upper limit: log(Lx/Lbol) < −4.01 to −4.15. That firmly excludes a saturated young star, but
     only marginally excludes −4.0.
5. **Statistical calibration.**
   - Antigravity calibrated its classifier on 6,000 synthetic stars it generated itself (TPR 97.5%). That tests the decision logic,
     not the data.
   - This lane ranks the target among real matched stars: 46 within 5° (frozen; p floor 0.021, so the frozen rule cannot pass, see
     AMENDMENTS A5) and 500 within 17° (post-outcome; p = 0.002 in both bands).
   - It also ran 10 published warm-disk stars as positives (9/9 with data flagged), and three known blends (Hephaistos D/E/G; the
     centroid test flags all three, D and E only marginally).
   - The positives are all far more extreme than the target (lowest W3 Sig 47 vs 30.6), so they only show that very large
     excesses are flagged.
   - Real-data calibration is the stronger test. Its weakness here is my own FREEZE flaw (too small a frozen field). That is
     disclosed. In the post-outcome extension the target's W3 Sig is 30.6 against a control maximum of 8.0, so the conclusion
     doesn't hinge on the p value (0.002 is the floor for N = 500 and carries no trial correction).
6. **Chance alignment.**
   - Antigravity computes P_chance ≈ 2e-8 per star (~2–4% over 10⁶ K dwarfs) from Σ_gal(W4 ≤ 6.36) = 0.54 deg⁻².
   - I did not recompute it, and the 0.54 deg⁻² density should be checked against published 22–24 µm counts.
   - The 10⁶ trial factor is the honest framing: a star like this is expected to turn up somewhere in an all-sky search.
   - Both audits leave a background dusty galaxy close to the star as the one alternative neither can exclude. With this lane's
     centroid limit, that means within ~1″ (≲1.4″ for a contaminant carrying the whole W3 excess).
7. **Label.**
   - Antigravity's frozen verdict class is `ANOMALOUS_OLD_WARM_EXCESS`. It is defined by its own FREEZE, but read publicly it
     suggests more than the data show.
   - This lane's verdict is UNEXPLAINED_EXCESS (W3), with natural warm dust as the default reading. Coincident sources within
     ~1″ are not excluded. By the letter of my FREEZE, W3 is NO_EXCESS (the frozen p threshold cannot be met) and W4 is
     ARTIFACT (literal A1). T_dust and f need W4; with W3 alone, f is 1.2–5% depending on the unknown temperature.
   - Old stars with ~1% warm dust are a known rare class: BD+20 307, a Gyr-old binary with f ~ 4% (arXiv:1010.6218), and the
     extreme debris disks of Moór et al. 2021, mostly 10–150 Myr.
   - So "anomalous" is fair as "rare and unexplained", not as "beyond dust". Nothing in either audit needs anything but dust.

## Published analogue: Torlakcik 2026 (arXiv:2609.12034)
"An unresolved extreme warm infrared excess toward a nearby low-mass star" (Dyson Atlas survey, 20.8 M Gaia–2MASS–WISE stars):
| | Torlakcik 2026: Gaia DR3 2981818948336660224 | TIC 203332157 (this lane) |
|---|---|---|
| Star | Teff 3768 K (GSP-Phot), 127 pc | Teff ~4200–4400 K, K5–K6, 105 pc |
| T_dust, f | ~300–350 K, ~0.022 | ~225–230 K, ~0.014 (needs W4; W3 alone: f ~0.012–0.05) |
| Youth | BANYAN 99.6% field; FLAME multi-Gyr "poorly constrained"; more tests needed | BANYAN 1.000 field; no X-ray, UV, rotation, CMD or variability youth signs |
| Blend | 6.1″ Gaia neighbour cannot reproduce W3; 57–100% of W3 on target; W4 weak (S/N 6.3); background galaxy/AGN not excluded | no Gaia/PS1 neighbour within 12–15″; resolved Legacy neighbours hold ≤ 5% of the W3 excess; nothing within ~1″ excluded; W4 S/N 21.7 but ARTIFACT by the literal frozen rule |
| Conclusion | No technosignature claim; warm dust plausible; needs sub-arcsecond 10–15 µm imaging and MIR spectroscopy | same |

The two are the same kind of object, and TIC 203332157 is the cleaner case: brighter W4, no close Gaia neighbour, warmer star, a
fuller youth battery. Neither is evidence of technology. Torlakcik's 20.8 M-star search shows that such objects turn up at the
expected rate for a rare natural class. TIC 203332157's identifiers and coordinates were not found in Torlakcik's arXiv v1 HTML
text or tables (searched 2026-12-14; supplementary files, if any, not checked).

## What a decisive test looks like (both audits agree)
Sub-arcsecond 10–20 µm imaging (JWST/MIRI or VLT/VISIR): is the 12 µm source on the star, and has it moved 1.5″ with the star since
2010? An N-band spectrum would show whether there is a silicate feature, which would confirm dust. Agreement on these next steps
between two independent pipelines is the useful output.

## Net
The two blind pipelines agree on every physical number they both measure. The differences are vetting details:
- Literature status: possibly already in Mizuki et al. 2024; unverified.
- Legacy Tractor: W3 shows no resolved contaminant; W4 is unreliable there, and ARTIFACT by my literal frozen rule.
- GALEX: a detection, not a non-detection.
- X-ray: limit added.
- Calibration: real matched stars rather than synthetic ones.

None of these makes the W3 excess go away. The default reading is natural warm dust around a K dwarf that is not young. That is a
reading, not a result: the dust temperature and luminosity need W4, a contaminant within ~1″ is not excluded, and the age is only
bounded from below. The literature status should be checked against the Mizuki et al. table before either audit is described as
a new find.
