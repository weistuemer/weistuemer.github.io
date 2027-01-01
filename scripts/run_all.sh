#!/usr/bin/env bash
# Rechnet alle Tabellen, Kennwerte und Abbildungen des Artikels neu.
# Aufruf aus dem Ordner scripts/:   bash run_all.sh
set -euo pipefail
CSV=data/Diphthongierung.csv; KZ=output/tables/Diphthongierung_kuerzel.csv; T=output/tables; F=output/figures
mkdir -p $T $F
python3 scripts/00_regionen_kuerzel.py $CSV $KZ
python3 scripts/01_descriptive_gtests_lindgren.py --input $KZ --outdir output
python3 scripts/02_spatiotemporal_snct.py --input $CSV --outdir $T
python3 scripts/03_compare_wein_haus.py --input $KZ --outdir output
Rscript scripts/04_separate_gams_wein_haus.R $CSV $T
Rscript scripts/05_combined_gam_wein_haus.R $CSV $T
Rscript scripts/06_gam_effectplots_mgcv.R $CSV $F $T
python3 scripts/07_snct_permutation.py $CSV $F/snct_permutation.png | tee $T/07_snct_permutation.txt
python3 scripts/08_region_zeit_prozent.py $CSV $F | tee $T/08_region_zeit_prozent.txt
python3 scripts/09_bandeffekt.py $CSV | tee $T/09_bandeffekt.txt
Rscript scripts/10_gam_band.R $CSV | tee $T/10_gam_band.txt
python3 scripts/11_genitiv.py data/genitiv_tokens.csv | tee $T/11_genitiv.txt
Rscript scripts/12_karten.R $CSV $F | tee $T/12_karten.txt
python3 scripts/13_robustheit_snct.py $CSV | tee $T/13_robustheit_snct.txt
Rscript scripts/14_robustheit_gam.R $CSV | tee $T/14_robustheit_gam.txt
echo "Fertig."
