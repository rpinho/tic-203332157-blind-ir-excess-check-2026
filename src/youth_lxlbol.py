"""log(Lx/Lbol) upper limits from eROSITA (results/youth/erosita.json) and a ROSAT 2RXS detection-limit estimate.
Lbol: M_G + BC_G (Andrae+2018 polynomial, Teff 4399 K) with A_G = 0 (low-extinction bound, conservative for Lx/Lbol) and with
GSP-Phot A_G = 0.34; FLAME lum 0.147 Lsun also listed. d = 1000/plx. Writes results/youth/lxlbol.json."""
import json, numpy as np
plx, G, teff = 9.4853, 12.506218, 4399.4
d_cm = 1000/plx * 3.0857e18; area = 4*np.pi*d_cm**2
dT = teff - 5772; bc = 6.0e-02 + 6.731e-05*dT - 6.647e-08*dT**2 + 2.859e-11*dT**3 - 7.197e-15*dT**4
e = json.load(open("results/youth/erosita.json"))
out = {"distance_pc": round(1000/plx, 2), "BC_G": round(bc, 3), "Lbol_Lsun": {}, "logLx_over_Lbol_UL": {}}
Ls = {}
for lab, ag in (("AG0", 0.0), ("AG0.34", 0.34)):
    Mbol = G + 5*np.log10(plx/100) - ag + bc; Ls[lab] = 10**((4.74 - Mbol)/2.5); out["Lbol_Lsun"][lab] = round(Ls[lab], 4)
Ls["FLAME"] = 0.147; out["Lbol_Lsun"]["FLAME"] = 0.147
fl = {"eRASS1_DR1_0.2-2.3keV": e["UL_DR1_eRASS1_024"]["UL_B"], "eRASS:3_DR2_0.2-2.3keV": e["UL_DR2_eRASSc3_024"]["UL_B"],
      "ROSAT_2RXS_limit_estimate_0.1-2.4keV": 1.0e-13}
for k, F in fl.items():
    out["logLx_over_Lbol_UL"][k] = {"flux_UL_cgs": F, "logLx_UL": round(float(np.log10(F*area)), 2),
                                    **{f"with_L_{l}": round(float(np.log10(F*area/(L*3.828e33))), 2) for l, L in Ls.items()}}
out["note"] = ("eRODat UL_B = Bayesian upper limit from the eRODat upper-limit service (Tubin-Arenas+2024), ECF for its default "
               "absorbed power law; a 0.3-1 keV coronal spectrum changes the ECF by tens of percent (~0.1 dex). The ROSAT number is "
               "the typical 2RXS detection limit at ~400 s exposure, not a measured limit at this position.")
json.dump(out, open("results/youth/lxlbol.json", "w"), indent=1); print(json.dumps(out, indent=1))
