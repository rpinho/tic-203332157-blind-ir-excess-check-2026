# Departures: worker `sed` (FREEZE "Secondary (physical) SED")

1. **[M/H] = 0, not +0.21.** The BT-Settl-CIFIST grid on SVO is solar-only.
2. **logg 4.64 rounded to 4.5** (the nearest grid point); 5.0 was run as a sensitivity case.
3. **Preferred photosphere is not the FREEZE grid point.** The literal FREEZE model (4400/4.5/0.0, A=0) fits BP..Ks with
   chi2 = 211 for 6 bands, and it makes a spurious W1/W2 excess. The lowest-chi2 case of 10 (decided on optical/NIR only,
   before looking at dust numbers) is 4200/5.0, A=0, with chi2 = 2.9 for 8 bands. Both are reported. T_dust (235 vs 225 K) and
   f (0.0159 vs 0.0142) differ by about 10%.
4. **Extinction A = 0 adopted, not GSP-Phot A_G = 0.34.** 0.34 exceeds the total SFD/S&F column on this sightline
   (E(B-V) = 0.078-0.091). A_G = 0.34 is kept as a sensitivity case: f = 0.010-0.011, T = 210-225 K.
5. **Gaia XP synthetic photometry not used.** It is not on IRSA TAP, and the ESA archive is down today.
6. **AKARI, IRAS, SEIP, Herschel, MSX: no catalog rows.** Survey coverage of the position was not verified image by image. The
   AKARI/IRAS limits are nominal survey values (Ishihara+2010, Yamamura+2010, Moshir+1992), not measured local limits.
7. **Synthetic magnitudes use CALSPEC Vega (`alpha_lyr_stis_012`).** SVO's quoted zero points were not used, so the dust and
   the star get identical band integration. The check against SVO agrees within 2%, W4 within 4.6%. W4 x0.92 was run as a
   red-source sensitivity case.
8. **MC Teff weighting is uniform over 4200/4300/4400**, even though 4400 fits poorly. This is conservative: it widens the
   intervals.
9. **AllWISE W1-W4 only for the excess fit.** The W1/W2 cross-checks (CatWISE, unWISE) agree; NEOWISE variability is left to
   other workers.
