#!/usr/bin/env python3
"""
Anteile der Varianten je Region und 50-Jahres-Zeitraum (gestapelte Prozentbalken)
sowie Belegdichte und Diphthonganteil je Jahrzehnt mit Spearman-Korrelation.

Aufruf (aus dem Ordner scripts/):
python scripts/08_region_zeit_prozent.py data/Diphthongierung.csv output/figures
"""
import sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from scipy import stats

CSV = sys.argv[1] if len(sys.argv) > 1 else "data/Diphthongierung.csv"
OUT = sys.argv[2] if len(sys.argv) > 2 else "output/figures"
KURZ = dict(CH="CH", Elsass="Elsass", MDT="hess./frk.", NDT="nd.", OOD="oobd.", WMD="wmd.", WOD="wobd.")
ORDER = ["nd.", "wmd.", "hess./frk.", "wobd.", "Elsass", "CH", "oobd."]
x = pd.read_csv(CSV, sep=";")
x["jahr"] = pd.to_numeric(x["Jahr eigene"], errors="coerce")
x["reg"] = x["Region eigene"].map(KURZ)

for l, m, dp in (("Wein", "i", "ei"), ("Haus", "u", "au")):
    mix = m + "_" + dp
    v = x[x[l].isin([m, dp, mix]) & x.jahr.notna() & x.reg.notna()].copy()
    v["P"] = (v.jahr // 50 * 50).astype(int)
    per = sorted(v.P.unique())
    print(l, "Weistümer mit Jahr und Region:", len(v))
    fig, axs = plt.subplots(len(ORDER), 1, figsize=(7.2, 9.6), sharex=True)
    for ax, rg in zip(axs, ORDER):
        s = v[v.reg == rg]
        t = pd.crosstab(s.P, s[l]).reindex(index=per, columns=[m, mix, dp], fill_value=0)
        n = t.sum(axis=1)
        unten = np.zeros(len(per))
        for c, farbe in ((m, "#e66101"), (mix, "#1b9e77"), (dp, "#5e3c99")):
            h = (t[c] / n.replace(0, np.nan) * 100).fillna(0).values
            for bar, k in zip(ax.bar(range(len(per)), h, bottom=unten, color=farbe, width=.8), n.values):
                bar.set_alpha(1 if k >= 5 else .35)
            unten += h
        for i, k in enumerate(n.values):
            if k: ax.text(i, 103, str(int(k)), ha="center", va="bottom", fontsize=7)
        ax.set_ylim(0, 120); ax.set_yticks([0, 50, 100]); ax.set_title(rg, loc="left", fontsize=9)
        ax.spines[["top", "right"]].set_visible(False)
    axs[-1].set_xticks(range(len(per)))
    axs[-1].set_xticklabels([f"{p}–{p+49}" for p in per], rotation=45, ha="right", fontsize=8)
    fig.legend(handles=[Patch(color="#e66101", label=f"Monophthong ({m})"), Patch(color="#1b9e77", label="beide"),
                        Patch(color="#5e3c99", label=f"Diphthong ({dp})")], loc="upper center", ncol=3, frameon=False, fontsize=8)
    fig.supylabel("Anteil der Weistümer (%)", fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, .97))
    fig.savefig(f"{OUT}/regionen_zeit_prozent_{l.lower()}.png", dpi=300); plt.close(fig)

for l, m, dp, name in (("Wein", "i", "ei", "Korrelation_Check.png"), ("Haus", "u", "au", "Korrelation_Check_Haus.png")):
    v = x[x[l].isin([m, dp, m + "_" + dp]) & x.jahr.notna()]
    g = v.assign(D=v.jahr // 10 * 10).groupby("D")[l].agg(n="size", p=lambda z: (z == dp).mean())
    g = g[g.n >= 5]
    r, p = stats.spearmanr(g.n, g.p)
    print(f"{l} Belegdichte und Diphthonganteil: rho={r:.2f}, p={p:.2f}, Jahrzehnte={len(g)}")
    fig, ax = plt.subplots(figsize=(7.2, 4))
    ax.bar(g.index, g.n, width=8, color="#2c3e50", alpha=.3)
    ax.set_ylabel("Anzahl Weistümer"); ax.set_xlabel("Jahrzehnt")
    a2 = ax.twinx(); a2.plot(g.index, g.p, color="#5e3c99", marker="o"); a2.set_ylim(0, 1.05)
    a2.set_ylabel(f"Anteil nur Diphthong ({dp})", color="#5e3c99")
    fig.tight_layout(); fig.savefig(f"{OUT}/{name}", dpi=300); plt.close(fig)
