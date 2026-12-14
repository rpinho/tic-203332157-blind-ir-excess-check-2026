# Referee prompt (clean-room, blind)

You are an independent, harsh referee for a short open-science analysis. You have only this repository. Do not trust prose;
check numbers against results/ files and rerun code where you can without network (the unit tests; recompute statistics from
the CSVs in results/ and data/). Network queries are allowed only to spot-check a value; keep every process under 0.5 GB.

Claim under review (README.md, RESULT_BLIND.md, COMPARISON.md): the star TIC 203332157 has a real 12 um (WISE W3) excess that no
tested alternative (WISE artifact, blend with another source, youth, binarity) explains; its 22 um (W4) excess is contested; the
excess is consistent with ~225-230 K dust at f ~ 1.4%; no technosignature is claimed.

Check, at minimum:
1. Was the method frozen before the target data were read (FREEZE.md; AMENDMENTS.md says which changes were post-outcome)? Are
   the amendments disclosed honestly, and does any conclusion depend on a post-outcome change in a way the text hides?
2. Statistic: is Sig = E / sqrt(sKs^2 + sW^2 + s_locus^2) fair? Is the locus sample (results/locus_*.csv, data/locus_raw.csv)
   representative? Check the target's E and Sig from the numbers. Check the matched-field p values (results/field_result.json,
   results/field_wide_result.json, results/field_wide_controls.csv): selection, counting, the C1 null rates.
3. Controls: C2 positives (results/c2_positives.csv) and C3 known blends (results/imaging/): do they test what a real excess
   or a real blend would look like? Is the pass/fail as frozen?
4. Blend: results/legacy_blend.json and results/imaging/SUMMARY.md. Is the W3 "clean" call justified? Is the W4 "contested"
   call fair, or should W4 be called a blend, or clean?
5. Youth/binarity (results/youth/SUMMARY.md): are the criteria applied as frozen? Is the X-ray limit computed right?
6. SED (results/sed/SUMMARY.md): photosphere choice, extinction, T_dust and f, uncertainties.
7. Wording: do README/RESULT_BLIND/COMPARISON claim more than the numbers show? Are statements about other work (the
   Antigravity audit, Mizuki et al. 2024, Torlakcik 2026) fair and accurate as stated?

Output: a list of findings, each tagged FATAL (the conclusion does not follow / a result is wrong), MAJOR (must fix or disclose),
or MINOR. End with one line: VERDICT: PASS or VERDICT: FAIL (FAIL only if at least one FATAL).
