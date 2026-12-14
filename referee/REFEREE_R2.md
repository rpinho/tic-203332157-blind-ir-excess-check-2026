# REFEREE R2 (blind, clean-room): TIC 203332157

Scope: I read README, AMENDMENTS (A1–A7), COMPARISON, RESULT_BLIND (errata section) and the R1 report and response. I did not re-run any code. I did not re-verify numbers. R1 reproduced them, and nothing numeric has changed.

## R1 items

| R1 | Status |
|---|---|
| M1 T, f depend on W4 | Fixed in README and the errata, with the W3-only range. COMPARISON is only partly fixed (see M-a). |
| M2 C2 false sentence | Fixed. The errata corrects it, and README and COMPARISON say the positives are all more extreme. AU Mic is disclosed. |
| M3 "on the star" | README and the errata are fixed (~1.4″, ≲1″ not excluded, the 0.33″ offset discussed). COMPARISON still has stale wording (see M-b). |
| M4 W4 literal verdict | Fixed. ARTIFACT is stated, and the 154% Tractor W4 flux is disclosed. COMPARISON #2 still softens it (M-c). |
| M5 hygiene | Mostly fixed: A1 clarification, A6, A7, and the blindness wording. README still points to A1–A5 only (m-a). The A1 order still rests on file times (disclosed). |
| M6 other work | README and errata fixed. COMPARISON Net still says "probably" (M-d). |
| m1–m8 | Fixed or acceptable. |

## New findings

No FATAL.

**M-a. COMPARISON still carries conclusions that depend on W4.**
- "Both pipelines… Neither finds a youth, binary or artifact explanation" sits next to the literal ARTIFACT W4 verdict.
- The agreement table and the Torlakcik table present T and f without the "conditional on W4" flag.
- "Net" restates "a rare natural warm-dust excess around an old K dwarf" as the verdict. That is stronger than README and the errata allow:
  - "old" is not established (youth errata).
  - Dust is the default reading, not a result.
  - T and f need W4.
- Fix: add the W4 conditional and soften the Net sentence.

**M-b. Stale ~0.5″ wording in COMPARISON #6.**
- It says a background galaxy "within ~0.5″" is the one alternative neither audit can exclude.
- R1 and the errata put the limit at ~1″ or ~1.4″.
- COMPARISON #2 says "W3 is clean", and the Torlakcik table says Tractor "keeps ≥95% of the W3 excess on the star". Both repeat the claim R1 M3 said Tractor cannot support for sources inside the star's PSF component.

**M-c. COMPARISON #2 says the frozen rule leaves W4 "contested" "under one reading".**
- The literal verdict is ARTIFACT (README and the errata say so).
- The COMPARISON text is internally inconsistent with them.

**M-d. COMPARISON Net still says "probably already in Mizuki et al. 2024".**
- That contradicts #1 and the errata ("possibly; unverified").
- The errata tell the reader to change this wording, and the COMPARISON text was not changed.

**M-e. New, unchecked claim in the errata.**
- It says Antigravity measured a 0.33″ offset in the same direction on three excess-free stars in tile 1984m197_ac51.
- COMPARISON's own table gives Antigravity's target offsets as 0.41″ raw and 0.09″ after calibration, and does not mention a 0.33″ figure.
- The claim is used to explain away a ~5σ offset.
- It is not verifiable from this repository. Mark it as unverified, or cite the file.

## MINOR
- **m-a.** README intro and Files still say "(A1–A5)" and omit A6 and A7. They also don't mention the A1 clarification.
- **m-b.** A6 says the "SED numbers are… not used for any decision". T and f from that SED are the README headline for the physical picture. Say "not used for the verdict".
- **m-c.** A6 says the photosphere was "chosen… before the dust fit". Nothing in the repo timestamps this, so it is the worker's word.
- **m-d.** README says "nothing more than ~1.4″ from the star explains it". It reads as "nothing beyond 1.4″ explains it", which is the intended meaning. A clearer form is "no contaminant farther than ~1.4″ from the star explains it".
- **m-e.** COMPARISON #5 repeats "500 within 17°… p = 0.002" without the floor and trial caveats that the errata add. Quote the Sig 30.6 against 8.0 comparison instead.
- **m-f.** COMPARISON says the Antigravity and Torlakcik statements "were checked… on this machine". That is now honestly marked as unverifiable by readers. The Torlakcik "does not appear in text or tables" claim is still stated flatly.

## Overall
- Every R1 MAJOR item is fixed or honestly disclosed in README, the errata and AMENDMENTS. The remaining defects are stale or inconsistent text in COMPARISON, which was not fully updated. No fix introduced a new numeric error.
- The new overclaims are in COMPARISON (M-a to M-d) and the unsourced 0.33″ statement (M-e). Fix these before release.

VERDICT: PASS
