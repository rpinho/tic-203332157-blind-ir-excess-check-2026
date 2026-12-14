# sed: secondary (physical) SED of TIC 203332157 (Gaia DR3 3507313007364356608)

FREEZE rule tested: "Secondary (physical) SED". The FREEZE says it is **reported, not used for the Q1 decision**, so this rule
gives no verdict. It feeds A4 (BINARY_IR needs T_dust >= 700 K and W1/W2 in excess): **neither holds** (below).
Departures: DEPARTURES.md. Scripts: src/sed_pull.py (IRSA rows), src/sed_pull_svo.sh (SVO models and filters, CALSPEC Vega,
IRSA DUST), src/sed_fit.py (fit, MC, figure). Outputs here: cases.csv, photometry_adopted.csv, upper_limits.csv,
mc_draws.csv, sed_results.json, run_log.txt. Figure: figures/sed_tic203332157.png (and .pdf).

## Method
- **Photometry:** Gaia DR3 BP/G/RP (flux errors plus a 1% floor), 2MASS JHKs (plus 0.02), and AllWISE W1-W4 profile-fit mpro
  (plus the Jarrett+2011 calibration floors 2.4/2.8/4.5/5.7%). CatWISE2020 and unWISE W1/W2 were used as cross-checks:
  W1 9.801/9.804, W2 9.778/9.808, against AllWISE 9.785/9.767, which agree within 0.04 mag.
- **No catalog rows** within the search radius in: AKARI IRC (15") or FIS (40"), IRAS PSC or FSC (90"), Spitzer SEIP (6"),
  Herschel PACS 70/100/160 or SPIRE 250 PSC, MSX. AKARI and IRAS nominal survey limits are plotted as upper limits.
  All of them lie at least 2.3x above the fitted model (upper_limits.csv), so they do not constrain the warm dust.
- **Synthetic Vega magnitudes:** each SVO filter curve is integrated over the model and over CALSPEC Vega (alpha_lyr_stis_012),
  so colour corrections are handled the same way for the star and the dust. The zero points reproduce the SVO values to within
  2%, except W4 (4.6%). That W4 gap is the known red/blue W4 calibration issue, tested below.
- **Photosphere:** BT-Settl-CIFIST (SVO), scaled by weighted least squares to BP, G, RP, J, H and Ks. W1 and W2 are added only
  if each is within 3 sigma of the model. Ten cases were run: Teff 4200/4300/4400, logg 4.5/5.0, and A_G = 0 or 0.34
  (Fitzpatrick 1999, R_V = 3.1, with A_V solved so the band-integrated A_G = 0.34, which gives A_V = 0.46).
- **Extinction adopted: A = 0.** The *whole* Galactic column on this sightline is E(B-V) = 0.091 (SFD98) or 0.078 (S&F11), so
  A_G(total) is at most about 0.23. GSP-Phot's 0.34 is larger than the entire column for a star at 105 pc, b = +43 (inside the
  Local Bubble), so it is spurious. That is the usual GSP-Phot Teff/A_G degeneracy. The A_G = 0.34 cases are kept as
  sensitivity cases; they fit worse anyway.

## Photosphere
| case | chi2 (n bands) | W1/W2 added | L* (Lsun) | R* (Rsun) |
|---|---|---|---|---|
| 4400/4.5, A=0 (FREEZE grid point from GSP-Phot) | 211 (6) | none | 0.107 | 0.56 |
| 4400/4.5, A_G=0.34 (GSP-Phot pair) | 69 (8) | W1, W2 | 0.144 | 0.65 |
| 4300/4.5, A=0 | 57 (7) | W1 | 0.112 | 0.60 |
| 4200/4.5, A=0 (TIC Teff) | 22 (8) | W1, W2 | 0.117 | 0.65 |
| **4200/5.0, A=0 (preferred: lowest chi2)** | **2.9 (8)** | W1, W2 | **0.115** | **0.64** |

The GSP-Phot grid point 4400 K, unreddened, is too blue. BP comes out 0.1 mag faint and JHK about 0.13 mag bright against it,
and it creates a spurious 16-25% "excess" in W1/W2 (4.6 and 6.2 sigma). The colours want about 4200 K with no reddening,
consistent with the TIC Teff of 4238 K. The preferred photosphere was picked by the optical-NIR chi2, not by the dust result.

## Excess (preferred photosphere 4200/5.0, A=0)
| band | obs (mJy) | photosphere (mJy) | obs/phot | excess (mJy) | S/N |
|---|---|---|---|---|---|
| W1 3.4 um | 37.0 +/- 1.1 | 37.9 | 0.975 | -0.9 +/- 1.1 | -0.8 |
| W2 4.6 um | 20.9 +/- 0.7 | 20.5 | 1.016 | +0.3 +/- 0.7 | +0.5 |
| W3 12 um | 15.0 +/- 0.7 | 4.20 | **3.57** | **10.8 +/- 0.7** | **15.7** |
| W4 22 um | 22.8 +/- 1.6 | 1.10 | **20.8** | **21.7 +/- 1.6** | **13.6** |

Monte Carlo: 2000 draws over the photometric errors, with Teff drawn evenly from 4200/4300/4400 at A=0. That weighting is
conservative because 4400 fits poorly. W3/phot = 3.96 [3.54, 4.43] and W4/phot = 23.2 [20.4, 25.9] (median [16th, 84th]).
The excess is significant in all 10 cases, at more than 13 sigma in W3 and W4.

## Dust fit (only W3 and W4 carry excess, so 2 points for 2 parameters, with W1/W2 as constraints)
| model | T_dust (K) | f = L_IR/L* | R_dust, blackbody grains (au) | chi2 (W1-W4) |
|---|---|---|---|---|
| **single blackbody, preferred** | **225** (dchi2=1: 220-235) | **0.0142** | **0.52** | 0.90 |
| MC (errors + Teff 4200-4400) | 230 [220, 245] | 0.0150 [0.0139, 0.0161] | 0.48 [0.42, 0.54] | |
| modified blackbody, beta = 1 | 180 | 0.0129 | 0.81 | 0.92 |
| two blackbodies | 140 + 300 | 0.0166 | | 0.73 (not supported: dchi2 = 0.17 for 2 more parameters) |
| W4 flux x0.92 (red-source W4 calibration) | 235 | 0.0136 | | |
| all 10 photosphere cases | 210-235 | 0.0098-0.0160 | 0.46-0.70 | |

R_dust = (278.3 K / T)^2 (L*/Lsun)^0.5 au, with L* = 0.115 Lsun (MC 0.112 [0.107, 0.117]).

**Adopted: T_dust = 225 (+20/-10) K, f = 0.014 (+/-0.002 statistical plus Teff; range 0.010-0.016 including A_G = 0.34),
R_bb of about 0.5 au.**
- There is no hot component: W1 and W2 are photospheric, which caps any dust at 700 K or hotter at a few % of the W2 flux.
  The 1775 K "hot" component that a two-temperature fit finds with the 4400 K photosphere is an artifact of the wrong-Teff
  W1/W2 residual. So the A4 BINARY_IR condition (T >= 700 K with W1/W2 in excess) is not met.
- Colder dust is unconstrained. The IRAS 60 um limit (0.2 Jy) would still allow up to f of about 0.044 in 50 K dust, so f is
  the warm component only, a lower bound on the total.
- **Dyson reading (number only):** a covering factor gamma of about f, which is about 0.014, at T of about 225 K. That is a
  bare number, not a technosignature claim.

## Comparison with known warm-dust (extreme debris disk) stars
Values are from Moor et al. 2021, ApJ 910, 27 (arXiv:2103.00568), Table C1, which compiles the primary references (Song+2005,
Rhee+2008, Melis+2010, Zuckerman+2012, Meng+2014/2015, and others).
| star | SpT | age (Myr) | T_BB (K) | f |
|---|---|---|---|---|
| BD+20 307 | F9V (binary) | >= 1000 | 358-440 | 0.01-0.04 |
| HD 23514 | F5V | 125 (Pleiades) | 600-1080 | 0.02 |
| ID 8 (NGC 2547) | G6V | 35 | 400 | 0.025-0.032 |
| HD 15407(A) | F5V | 149 (AB Dor) | 500-1020 | 0.006-0.0097 |
| V488 Per | K3V | 85 (alpha Per) | 820 | 0.16 |
| HD 113766(A) | F2V | 15 (LCC) | 490 | 0.017 |
| HD 145263 | F2V | 10 (US) | 240-290 | 0.01-0.02 |
| HD 166191 | G0 | 10 | 760 | 0.06 |
| **TIC 203332157** | ~K5V, 4200 K | ? | **225** | **0.014** |

Moor+2021's six new AllWISE-selected extreme debris disks span T = 300-680 K and f = 0.01-0.07. TIC 203332157's f sits at the low end
of that class, comparable to HD 113766A and HD 145263. Its T is cooler than every listed system except HD 145263 (240-290 K).
Most of these systems are young (10-150 Myr). BD+20 307 is the only one older than a Gyr, and it is a binary.
The target is not in Moor+2021 (grep of the full text). Source PDF and extracted text: data/sed/lit/.
