"""Fetch TESS light curves of TIC 203332157 from MAST (SPOC 120-s S64; TESS-SPOC S10/37/64; QLP S10/37/64/91).
Product list from MAST CAOM (Mast.Caom.Filtered, target_name=203332157) on 2026-12-14: SPOC 20 s + 120 s in S64; QLP S10,37,64,91;
TESS-SPOC S10,37,64; also eleanor-lite, TGLC, T16, TARS (not used). Saves to data/youth/tess/."""
import os, urllib.request
T = "0000/0002/0333/2157"
urls = ["https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2023096110322-s0064-0000000203332157-0257-s_lc.fits"]
urls += [f"https://archive.stsci.edu/hlsps/qlp/s{s:04d}/{T}/hlsp_qlp_tess_ffi_s{s:04d}-0000000203332157_tess_v01_llc.fits" for s in (10, 37, 64, 91)]
urls += [f"https://archive.stsci.edu/hlsps/tess-spoc/s{s:04d}/target/{T}/hlsp_tess-spoc_tess_phot_0000000203332157-s{s:04d}_tess_v1_lc.fits" for s in (10, 37, 64)]
for u in urls:
    fn = "data/youth/tess/" + u.split("/")[-1].split("uri=")[-1].replace("mast:TESS/product/", "")
    if os.path.exists(fn): continue
    try: urllib.request.urlretrieve(u, fn); print("ok", fn, os.path.getsize(fn))
    except Exception as e: print("FAIL", u, e)
