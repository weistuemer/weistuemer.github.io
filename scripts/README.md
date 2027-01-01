# Reproduktionsskripte: Diphthongierung in den Grimmschen Weistümern

Stand: Januar 2027

## Daten

- `data/Diphthongierung.csv`: Handerhebung, 1.247 Weistümer (Spalten siehe `Diphthongierung/index.html`)
- `data/genitiv_tokens.csv`: Auszählung für die Genitivanalyse

## Pakete

```bash
pip install pandas numpy matplotlib scipy statsmodels
```

```r
install.packages(c("tidyverse", "mgcv", "viridisLite", "ggplot2", "sf", "rnaturalearth", "rnaturalearthdata"))
```

Gerechnet mit R 4.6.2 (mgcv 1.9-4) und Python 3.13 (pandas 3.0.5, numpy 2.5.3, scipy 1.18.1, statsmodels 0.15.0, matplotlib 3.11.2).

## Ausführen

Aus dem Ordner `scripts/` (der diese Datei enthält):

```bash
bash run_all.sh
```

Die Ergebnisse stehen danach in `output/tables/` und `output/figures/`.

## Skripte

- `scripts/00_regionen_kuerzel.py`: Ersetzt die Regionskürzel der Tabelle durch die im Artikel verwendeten Kürzel (Vorstufe für 01 und 03).
- `scripts/01_descriptive_gtests_lindgren.py`: Aggregation nach Region und 50-Jahres-Intervallen, Heatmaps, Log-Likelihood-Tests, Abgleich mit Lindgren.
- `scripts/02_spatiotemporal_snct.py`: Spatial Neighbor Consistency Test (SNCT) für Wein und Haus, k = 5.
- `scripts/03_compare_wein_haus.py`: Vergleich von Wein und Haus: Zeitverlauf und regionale Kopplung.
- `scripts/04_separate_gams_wein_haus.R`: Getrennte binomiale GAMs für Wein und Haus.
- `scripts/05_combined_gam_wein_haus.R`: Kombiniertes binomiales GAM mit lexemspezifischen raumzeitlichen Glättungstermen.
- `scripts/06_gam_effectplots_mgcv.R`: Effektplots der GAMs für ausgewählte Zeitschnitte.
- `scripts/07_snct_permutation.py`: Zufallswert des SNCT (500 Permutationen) mit Abbildung.
- `scripts/08_region_zeit_prozent.py`: Anteile nach Region und Zeit, Zellenbesetzung, Zeitverteilung, Belegdichte.
- `scripts/09_bandeffekt.py`: Vergleich der Bände und Bearbeiterperioden, SNCT mit Permutation innerhalb der Bände, McNemar-Test, Kreuzkorrelation.
- `scripts/10_gam_band.R`: GAMs mit Band bzw. Bearbeiterperiode als zusätzlichem Prädiktor.
- `scripts/11_genitiv.py`: Genitivanalyse auf Grundlage der Auszählung in data/genitiv_tokens.csv.
- `scripts/12_karten.R`: Karten nach Band, Region und Variante.
- `scripts/13_robustheit_snct.py`: Robustheit des SNCT (andere Nachbarzahlen, ohne Nachbarn am selben Ort, Entfernungen in km, Gewicht der Zeit).
- `scripts/14_robustheit_gam.R`: Robustheit der GAMs (Basisgröße, Zufallseffekte für Ort und Weistum, additives Modell, Kreuzvalidierung nach Orten); rechnet einige Minuten.

## Hinweis zur Kodierung

In den binomialen Modellen werden nur eindeutige Varianten genutzt (`Wein`: `i` = 0, `ei` = 1; `Haus`: `u` = 0, `au` = 1). Mischformen (`i_ei`, `u_au`) sind dort ausgeschlossen. In den deskriptiven Aggregationen zählen sie als 0,5.
