#!/usr/bin/env python3
"""
Stichprobengrößen, Bandtabelle, Bearbeitereffekt (logistische Regression),
bandinterne Permutation des SNCT, Gleichlauf der Lexeme (McNemar) und Kreuzkorrelation.

Aufruf (aus dem Ordner scripts/): python scripts/09_bandeffekt.py data/Diphthongierung.csv
"""
import sys
from math import comb
import numpy as np, pandas as pd
import statsmodels.formula.api as smf

CSV = sys.argv[1] if len(sys.argv) > 1 else "data/Diphthongierung.csv"
LEX = {"Wein": ("i", "ei"), "Haus": ("u", "au")}
x = pd.read_csv(CSV, sep=";")
for c in "XY": x[c] = pd.to_numeric(x[c].astype(str).str.replace(",", "."), errors="coerce")
x["jahr"] = pd.to_numeric(x["Jahr eigene"], errors="coerce")
x["reg"] = x["Region eigene"]
x["spaet"] = x.Band.isin([5, 6]).astype(int)
xy = x.X.notna() & x.Y.notna()
w, h = x.Wein.notna(), x.Haus.notna()

print("Weistümer", len(x), "| Wein", w.sum(), "| Haus", h.sum(), "| beide", (w & h).sum(), "| mind. eines", (w | h).sum(), "| keines", (~w & ~h).sum())
print("mit Koordinaten: alle", xy.sum(), "Wein", (w & xy).sum(), "Haus", (h & xy).sum())
grenzen = [(1200, 1249), (1250, 1299)] + [(a, a + 49) for a in range(1300, 1750, 50)] + [(1750, 1800)]
print("Zeit:", [(f"{a}-{b}", int(x.jahr.between(a, b).sum())) for a, b in grenzen], "undatiert", int(x.jahr.isna().sum()))
for l, (m, d) in LEX.items():
    ok = xy & x.jahr.notna()
    print(l, "Koordinaten und Jahr: mit Mischformen", int((ok & x[l].notna()).sum()), "ohne", int((ok & x[l].isin([m, d])).sum()))
    for r in ("NDT", "OOD"):
        s = x[(x.reg == r) & x[l].notna()]; dt = s[s.jahr.notna()]; mo = dt[dt[l] == m].jahr
        print("  ", r, "gesamt", len(s), "datiert", len(dt), dt[l].value_counts().to_dict(), "nur Monophthong im 16. Jh.", int(mo.between(1500, 1599).sum()), "ab 1600", int((mo >= 1600).sum()))

print("\nBand | n Wein | % diph | n Haus | % diph")
for b in range(1, 7):
    z = [b]
    for l, (m, d) in LEX.items():
        v = x[(x.Band == b) & x[l].isin([m, d])][l]; z += [len(v), round(100 * (v == d).mean())]
    print(*z, sep=" | ")

cub = "zX+zY+I(zX**2)+I(zY**2)+zX:zY+I(zX**3)+I(zY**3)+I(zX**2):zY+zX:I(zY**2)"
print("\nBearbeiterperiode (Bände 5-6 gegenüber 1-4), ohne oobd. und nd.")
for l, (m, d) in LEX.items():
    s = x[x[l].isin([m, d]) & x.jahr.notna() & x.reg.isin(["WMD", "Elsass", "MDT", "CH", "WOD"])].copy()
    s["y"] = (s[l] == d).astype(int)
    print(s.groupby(["reg", "spaet"]).agg(n=("y", "size"), anteil=("y", "mean"), jahr_median=("jahr", "median")).round(2).to_string())
    for name, f, g in (("Region+Jahr", "y~C(reg)+zjahr+spaet", s), ("Region+Jahr-Spline+Lage", "y~C(reg)+bs(zjahr,df=4)+" + cub + "+spaet", s[s.X.notna() & s.Y.notna()])):
        g = g.copy()
        for c in ("X", "Y", "jahr"): g["z" + c] = (g[c] - g[c].mean()) / g[c].std()
        mod = smf.logit(f, g).fit(disp=0, maxiter=300); lo, hi = np.exp(mod.conf_int().loc["spaet"])
        print(f"{l} {name}: N={int(mod.nobs)} OR={np.exp(mod.params['spaet']):.2f} [{lo:.2f}; {hi:.2f}] p={mod.pvalues['spaet']:.3f}")

print("\nSNCT mit Permutation nur innerhalb der Bände (1000x)")
rng = np.random.default_rng(1)
for l, (m, d) in LEX.items():
    t = x[x[l].isin([m, d]) & x.jahr.notna() & xy]
    P = t[["X", "Y", "jahr"]].to_numpy(float); P = (P - P.mean(0)) / P.std(0)
    y = (t[l] == d).to_numpy(); band = t.Band.to_numpy()
    D = ((P[:, None] - P[None]) ** 2).sum(-1); np.fill_diagonal(D, np.inf)
    for same in (False, True):
        nb = np.argsort(np.where(band[:, None] == band[None], D, np.inf) if same else D, axis=1, kind="stable")[:, :5]
        res = []
        for _ in range(1000):
            yy = y.copy()
            for b in np.unique(band): ix = np.where(band == b)[0]; yy[ix] = rng.permutation(yy[ix])
            res.append(100 * (yy[nb] == yy[:, None]).mean())
        obs = 100 * (y[nb] == y[:, None]).mean()
        print(f"{l} {'Nachbarn aus demselben Band' if same else 'alle Nachbarn'}: N={len(t)} beobachtet {obs:.1f} | Permutation {np.mean(res):.1f} ({min(res):.1f}-{max(res):.1f}), erreicht {sum(r >= obs for r in res)}")

s = x[x.jahr.between(1400, 1599) & x.Wein.isin(["i", "ei"]) & x.Haus.isin(["u", "au"])]
W, H = s.Wein == "ei", s.Haus == "au"; b, c = (W & ~H).sum(), (~W & H).sum(); n = b + c
p = min(1, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n) if n else 1
print(f"\nWeistümer 1400-1599 mit beiden Lexemen: {len(s)}, beide diph. {(W & H).sum()}, beide mono. {(~W & ~H).sum()}, nur Wein diph. {b}, nur Haus diph. {c}, McNemar p={p:.2f}")
ser = {}
for l, (m, d) in LEX.items():
    v = x[x.jahr.between(1200, 1800) & x[l].isin([m, d])]
    g = v.assign(P=v.jahr // 20 * 20).groupby("P")[l].agg(n="size", p=lambda z: (z == d).mean()); ser[l] = g[g.n >= 3].p
j = pd.concat(ser, axis=1).dropna().diff().dropna()
print("Kreuzkorrelation der differenzierten 20-Jahres-Reihen:", {k: round(float(j.Wein.corr(j.Haus.shift(k))), 2) for k in range(-3, 4)})
