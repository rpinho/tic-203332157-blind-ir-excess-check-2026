# Response to referee R1 (VERDICT: PASS; 6 MAJOR, 8 MINOR)

| Item | Action |
|---|---|
| M1 T, f depend on W4 | README and COMPARISON now say T and f need W4, and give the W3-only range (f ~0.012-0.047 over 150-400 K, the referee's numbers). RESULT_BLIND errata says the same. |
| M2 C2 "within range" false | Corrected in the RESULT_BLIND errata (30.6 is below the lowest positive, 47.3). README and COMPARISON say the positives are all far more extreme than the target. AU Mic was not scored; disclosed. |
| M3 "on the star" overstated | README says "nothing more than ~1.4″ from the star explains it" and that sources within ~1″ are not excluded. The 0.33″ W3-W1 offset is discussed (consistent with the same-tile systematic Antigravity measured on three excess-free stars, but unexplained). The missing unWISE centroids and C3 Legacy check are named next to the verdict in the errata. |
| M4 W4 literal verdict | Stated: by frozen precedence W4 is ARTIFACT. Tractor star W4 = 154% of AllWISE is disclosed, so the deblend fractions are unreliable. README no longer says "No conclusion here rests on W4". |
| M5 amendment hygiene | AMENDMENTS gets A1 clarification (what the hung first locus attempt computed: nothing; why the order rests on file times), A6 (SED photosphere and A = 0), A7 (post-hoc TESS period rule). Blindness is described as blind to Antigravity, not to the catalog excess. |
| M6 other work | "Unpublished is wrong" becomes "may be wrong; unverified", with no instruction to another group. COMPARISON says where the Antigravity and Torlakcik statements can be checked (not in this repository). |
| m1 sky region / p floor | README says "within 17°" and quotes the control maximum (Sig 8.0), not p. Errata notes that p is the floor and carries no trial correction. |
| m2 censored W4 controls | Errata: the W4 p says little (4.8% of controls detected). |
| m3 "old" | README: "not young ... can't say much about 0.1-0.7 Gyr". X-ray "only just tests -4.0". |
| m4 locus Ks range | Errata: +0.04 mag drift, negligible. |
| m5 IRAC 5.8 um | Removed from the README W3 blend list; errata says it confirms position only. |
| m6 "one W4 pixel" | Now "0.4% of the star's W4 pixels". |
| m7 gamma ~ f | No change (number only, no technosignature claim). |
| m8 environment | README gives Python 3.12 + requirements.txt and the offline test command. |
