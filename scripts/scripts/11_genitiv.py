#!/usr/bin/env python3
"""
Genitivanalyse an den Einzelbelegen (Simplizia), ausgezählt in den OCR-Volltexten der sechs Bände.
Aufruf (aus dem Ordner scripts/): python scripts/11_genitiv.py data/genitiv_tokens.csv
"""
import sys
import numpy as np, pandas as pd
from scipy.stats import chi2_contingency
from statsmodels.stats.contingency_tables import StratifiedTable
T = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "data/genitiv_tokens.csv", sep=";")
for l, m, d in (("Wein", "i", "ei"), ("Haus", "u", "au")):
    c = T[T.Lexem == l].pivot_table(index="Variante", columns="Genitiv", values="n", aggfunc="sum").loc[[m, d], ["ja", "nein"]].to_numpy()
    chi, p, _, _ = chi2_contingency(c, correction=False); n = c.sum(); V = np.sqrt(chi / n)
    q = 100 * c[0] / c.sum(0)
    print(f"{l}: {c.tolist()} N={n} | Monophthong Genitiv {q[0]:.1f} %, sonst {q[1]:.1f} %, gesamt {100*c[0].sum()/n:.1f} % | chi2={chi:.2f} p={p:.1e} V={V:.3f} [{V-1.96/np.sqrt(n):.3f}; {V+1.96/np.sqrt(n):.3f}] OR={c[0,0]*c[1,1]/(c[0,1]*c[1,0]):.2f}")
g = T[(T.Lexem == "Wein") & (T.Genitiv == "ja")].copy(); g["e"] = g.Form.str.endswith("es")
tabs = []
for b in range(1, 7):
    z = lambda e, v: float(g[(g.Band == b) & (g.e == e) & (g.Variante == v)].n.sum())
    t = np.array([[z(True, "i"), z(True, "ei")], [z(False, "i"), z(False, "ei")]]); tabs.append(t)
    print(f"Band {b}: mit -e- n={t[0].sum():.0f} {100*t[0,0]/t[0].sum():.1f} % | ohne -e- n={t[1].sum():.0f} {100*t[1,0]/t[1].sum():.1f} %")
s = sum(tabs); print(f"Gesamt: mit -e- n={s[0].sum():.0f} {100*s[0,0]/s[0].sum():.1f} % | ohne n={s[1].sum():.0f} {100*s[1,0]/s[1].sum():.1f} %")
S = StratifiedTable(tabs); lo, hi = S.oddsratio_pooled_confint()
print(f"Mantel-Haenszel-OR {S.oddsratio_pooled:.1f} [{lo:.1f}; {hi:.1f}], Homogenität p={S.test_equal_odds().pvalue:.2f}")
