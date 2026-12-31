#!/usr/bin/env python3
"""
Schreibt eine Kopie der Datentabelle mit den im Artikel verwendeten Regionenkürzeln (oobd., wobd., wmd., hess./frk., nd.).
Aufruf (aus dem Ordner scripts/): python scripts/00_regionen_kuerzel.py data/Diphthongierung.csv output/tables/Diphthongierung_kuerzel.csv
"""
import sys
import pandas as pd
M = {"OOD": "oobd.", "WOD": "wobd.", "WMD": "wmd.", "MDT": "hess./frk.", "NDT": "nd."}
d = pd.read_csv(sys.argv[1], sep=";", dtype=str, keep_default_na=False)
d["Region eigene"] = d["Region eigene"].replace(M)
d.to_csv(sys.argv[2], sep=";", index=False, encoding="utf-8")
print("geschrieben:", sys.argv[2], len(d), "Zeilen")
