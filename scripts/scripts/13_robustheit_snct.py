#!/usr/bin/env python3
"""
Robustheit des SNCT: andere Nachbarzahlen k, ohne Nachbarn am selben Ort,
Entfernungen in km (Länge und Breite gleich skaliert), anderes Gewicht der Zeit.
Jeweils 500 Permutationen der Variantenlabels.

Aufruf (aus dem Ordner scripts/): python scripts/13_robustheit_snct.py data/Diphthongierung.csv
"""
import sys
import numpy as np, pandas as pd

CSV = sys.argv[1] if len(sys.argv) > 1 else "data/Diphthongierung.csv"
x = pd.read_csv(CSV, sep=";")
for c in "XY": x[c] = pd.to_numeric(x[c].astype(str).str.replace(",", "."), errors="coerce")
x["jahr"] = pd.to_numeric(x["Jahr eigene"], errors="coerce")
rng = np.random.default_rng(1)

for l, (m, d) in {"Wein": ("i", "ei"), "Haus": ("u", "au")}.items():
    t = x[x[l].isin([m, d]) & x.jahr.notna() & x.X.notna() & x.Y.notna()]
    y = (t[l] == d).to_numpy()
    xy = t[["X", "Y"]].to_numpy(float)
    selber_ort = np.abs(xy[:, None] - xy[None]).max(-1) < 1e-6
    P = t[["X", "Y", "jahr"]].to_numpy(float); P = (P - P.mean(0)) / P.std(0)
    km = np.c_[t.X * 111.32 * np.cos(np.radians(t.Y.mean())), t.Y * 111.2]
    K = np.c_[(km - km.mean(0)) / km.std(0).mean(), P[:, 2]]
    zeit = lambda g: np.c_[P[:, :2], P[:, 2] * g]
    print(f"{l}: N={len(t)}, Orte={len(t.drop_duplicates(['X', 'Y']))}")
    def snct(Q, k=5, ohne_ort=False):
        D = ((Q[:, None] - Q[None]) ** 2).sum(-1); np.fill_diagonal(D, np.inf)
        if ohne_ort: D = np.where(selber_ort, np.inf, D)
        nb = np.argsort(D, axis=1, kind="stable")[:, :k]
        r = []
        for _ in range(500):
            z = rng.permutation(y); r.append(100 * (z[nb] == z[:, None]).mean())
        o = 100 * (y[nb] == y[:, None]).mean()
        return f"beobachtet {o:.1f} % | Zufall {np.mean(r):.1f} % (max. {max(r):.1f})"
    for k in (1, 3, 5, 10, 15, 20): print(f"  k={k}: {snct(P, k)}")
    print("  k=5, ohne Nachbarn am selben Ort:", snct(P, 5, True))
    print("  k=5, Entfernungen in km:", snct(K))
    for g in (0.5, 2): print(f"  k=5, Zeit mit Gewicht {g}:", snct(zeit(g)))
