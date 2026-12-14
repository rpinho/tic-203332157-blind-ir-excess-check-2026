# AMENDMENTS to FREEZE.md

A1 (2026-12-14, service-forced; made after the target's catalog row was seen, before any locus, Sig, control or p value was computed).
The ESA Gaia archive was down for maintenance and ARI Heidelberg now serves only DR4, so Gaia DR3 comes from IRSA TAP. IRSA keeps
Gaia and AllWISE/2MASS in different databases (no server-side join) and does not index random_index (a COUNT over a random_index slice
did not return in > 10 min). The reference-locus sample is therefore drawn from seeded random 5-deg cones (seed 20261214, cone centres
uniform on the sphere with |b| > 25 deg so the whole cone is at |b| > 20; rows also required |b| > 20), deduplicated, in cone order,
first 20,000 passing rows; AllWISE and 2MASS rows are attached by TAP upload (AllWISE designation from gaia_dr3_allwise_best_neighbour,
2MASS by tmass_key = pts_key). All other locus cuts are as frozen. The locus does not depend on the target.

A2 (same day, service-forced). Gaia nss_two_body_orbit is not on IRSA; non_single_star from gaia_source is used for A4.
   Implementation note: a fixed seeded list of cones (first 220, then extended to 300 with the same seed so the first 220 are
   unchanged, because 5-deg cones overlap and deduplication left 18,705 rows after 220) is fetched in 3 parallel shards with
   per-cone caching; assembly is strictly in cone order, so sharding does not change the sample.

A3 (post-outcome, interpretation only; no threshold changed). FREEZE A2(i) says BLEND "if DR10 Tractor assigns >= 50% of the
measured W3 (or W4) excess flux to other sources". It does not say whether negative forced fluxes of neighbours count. Tractor fits
all sources jointly, so the flux it assigns to other sources is their signed sum; that is adopted as the primary reading. The
positive-only sum is reported alongside. This choice was made after seeing that the two readings disagree for W4 (signed -36%,
positive-only +58%) and agree for W3 (2% / 5%). Because of that, no conclusion rests on W4 alone: the verdict is stated for W3, and
W4 is reported as contested.

A4 (post-outcome, reporting only). FREEZE A1 lists "w3/w4 saturation" as an artifact flag without a threshold. AllWISE gives
w4sat = 0.004 (0.4% of W4 pixels flagged saturated) and w4flg = 17 for the target, at W4 = 6.36 mag, far fainter than W4
saturation (~0 mag; the AllWISE supplement attributes such flags in faint sources to charged-particle hits). Read literally, A1
flags W4 as ARTIFACT; this is reported as such, and W4 is treated as contested. W3 carries no flag (w3sat 0, w3flg 0).

A5 (post-outcome; a design flaw in the FREEZE, reported, not hidden). The frozen matched field reached only N = 46 matched dwarfs
at the 5-deg maximum (nearby K dwarfs at G ~ 12.5 are ~0.6 per sq deg). With N = 46 the smallest possible p is 1/47 = 0.021, so the
frozen catalog-level rule (Sig >= 3 AND p < 0.01) cannot be met by any star, whatever its excess. The frozen result is reported as
is (Q1 NOT MET by the frozen rule, p = 0.021 in both bands, target above all 46 controls). An extension, decided after seeing this,
grows the same matched selection to 10-30 deg until >= 500 controls with AllWISE + Ks (src/field_wide.py) and recomputes p and C1.
It is labelled post-outcome wherever it is used.

A1 clarification (after referee R1). Before A1, one locus attempt using the random_index query ran for >10 min and returned no
rows; no locus, Sig, control or p value was computed from it. The worker scripts (imaging, SED, youth) were running at the time
and produced their own outputs, but none uses the locus. field.py and positives.py had been written, and were first run after
the cone-based locus existed. The FREEZE commit (051c6d4a77) is the only commit before the RESULT_BLIND commit (2a9bf33d11), so
the order inside that window rests on file times and this statement, not on git.

A6 (analysis-time, SED; from results/sed/DEPARTURES.md). The FREEZE SED photosphere is BT-Settl-CIFIST at the GSP-Phot
Teff/logg/[M/H] rounded to the grid. That point (4400/4.5/0.0) fits the optical and NIR badly (chi2 = 211 over 6 bands). The
SED worker reported the lowest-chi2 of 10 cases (4200/5.0, A = 0; chosen on optical/NIR only, before the dust fit) alongside
it. A = 0 is used in the SED because GSP-Phot A_G = 0.34 exceeds the total Galactic column there (SFD/S&F E(B-V) 0.078-0.091),
while the primary Sig statistic de-reddens with A_G = 0.34 as frozen (a 0.007 mag effect on E3). SED numbers are secondary and
not used for the verdict. The order (photosphere chosen on optical/NIR before the dust fit) is the worker's statement;
nothing in the repository timestamps it.

A7 (analysis-time, youth; from results/youth/DEPARTURES.md). FREEZE gives no rule for calling a TESS period. The worker used
"consistent within 10% across sectors and pipelines", set after seeing the periodograms (post-hoc). The amplitude argument
(<= 0.6 ppt) gives the same answer without it.
