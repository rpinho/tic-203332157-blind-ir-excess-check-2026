import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from excess import sig
def _loci(tmp):
    for c in ("dwarf", "giant"):
        for b in (3, 4):
            pd.DataFrame({"lo": [1.0, 1.5], "hi": [1.5, 2.0], "xmean": [1.25, 1.75], "median": [0.1, 0.2], "scatter": [0.03, 0.03],
                          "n": [100, 100]}).to_csv(f"{tmp}/locus_{c}_w{b}.csv", index=False)
def test_sig_and_upper_limits(tmp_path):
    _loci(tmp_path)
    df = pd.DataFrame({"cls": ["dwarf", "dwarf"], "bp_rp": [1.5, 1.5], "k_m": [10.0, 10.0], "k_cmsig": [0.04, 0.04],
                       "w3mpro": [9.0, 9.85], "w3sigmpro": [0.0, 0.0], "w4mpro": [8.0, 8.0], "w4sigmpro": [0.0, 0.0],
                       "wq": ["AAAA", "AAAU"]})
    s = sig(df, root=str(tmp_path))
    # locus at 1.5 = 0.15; E3 = 1.0 - 0.15 = 0.85; sigma = sqrt(0.04^2 + 0.03^2) = 0.05 -> 17
    assert abs(s.E3[0] - 0.85) < 1e-9 and abs(s.Sig3[0] - 17.0) < 1e-6
    assert np.isinf(s.Sig4[1]) and s.Sig4[1] < 0          # U in W4 never an excess
    assert abs(s.Sig3[1] - 0.0) < 1e-6
def test_dereddening(tmp_path):
    _loci(tmp_path)
    df = pd.DataFrame({"cls": ["dwarf"], "bp_rp": [1.5], "k_m": [10.0], "k_cmsig": [0.04], "w3mpro": [9.0], "w3sigmpro": [0.0],
                       "w4mpro": [8.0], "w4sigmpro": [0.0], "wq": ["AAAA"], "ag": [1.0]})
    s = sig(df, ag_col="ag", root=str(tmp_path))
    assert abs(s.E3[0] - (0.85 - (0.078 - 0.056))) < 1e-9
