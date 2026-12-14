#!/bin/sh
# SVO + CALSPEC inputs for src/sed_fit.py (worker `sed`). Run from the lane dir.
set -e
mkdir -p data/sed/models data/sed/filters
# BT-Settl-CIFIST grid (solar only): fid 248=4200/4.5, 249=4200/5.0, 255=4300/4.5, 262=4400/4.5, 263=4400/5.0
curl -sL -m 90 "https://svo2.cab.inta-csic.es/theory/newov2/ssap.php?model=bt-settl-cifist&REQUEST=queryData&teff_min=4200&teff_max=4400&logg_min=4.5&logg_max=5.0" -o data/sed/svo_query.xml
for f in 248 249 255 262 263; do
  curl -sL -m 180 "https://svo2.cab.inta-csic.es/theory/newov2/ssap.php?model=bt-settl-cifist&fid=$f&format=ascii" -o data/sed/models/btsettl_cifist_fid$f.txt
done
for id in Gaia/Gaia3.Gbp Gaia/Gaia3.G Gaia/Gaia3.Grp 2MASS/2MASS.J 2MASS/2MASS.H 2MASS/2MASS.Ks WISE/WISE.W1 WISE/WISE.W2 WISE/WISE.W3 WISE/WISE.W4 AKARI/IRC.S9W AKARI/IRC.L18W IRAS/IRAS.12mu IRAS/IRAS.25mu; do
  curl -sL -m 60 "https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID=$id" -o data/sed/filters/$(echo $id | tr '/' '_').xml
done
curl -sL -m 180 -o data/sed/alpha_lyr_stis_012.fits https://archive.stsci.edu/hlsps/reference-atlases/cdbs/current_calspec/alpha_lyr_stis_012.fits
curl -sL -m 60 "https://irsa.ipac.caltech.edu/cgi-bin/DUST/nph-dust?locstr=198.412502+-19.634674+equ+j2000&regSize=5.0" -o data/sed/irsa_dust.xml
