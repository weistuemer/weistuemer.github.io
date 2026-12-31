#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SNCT gegen Zufall: 500 zufällige Vertauschungen derselben Belege.
Aufruf: python scripts/07_snct_permutation.py data/Diphthongierung.csv output/figures/snct_permutation.png
"""
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

import sys
CSV = sys.argv[1] if len(sys.argv)>1 else "data/Diphthongierung.csv"
OUT = sys.argv[2] if len(sys.argv)>2 else "output/figures/snct_permutation.png"
ECNURED, GRAU, HELL = "#054479", "#6e6e6e", "#c9c9c9"
VAR = {"Wein": ("i", "ei", "mhd. î  (wîn / wein)"),
       "Haus": ("u", "au", "mhd. û  (hûs / haus)")}
rng = np.random.default_rng(20260928)

df = pd.read_csv(CSV, sep=";", engine="python")
def num(v):
    try: return float(str(v).replace(",", "."))
    except (TypeError, ValueError): return np.nan

fig, axes = plt.subplots(1, 2, figsize=(14.2, 5.6))
for ax, (v, (mono, diph, titel)) in zip(axes, VAR.items()):
    d = df.copy()
    d["X_num"] = d["X"].apply(num); d["Y_num"] = d["Y"].apply(num)
    d["J"] = pd.to_numeric(d["Jahr eigene"], errors="coerce")
    d["bin"] = d[v].map({mono: 0, diph: 1})
    d = d.dropna(subset=["X_num", "Y_num", "J", "bin"])
    C = d[["X_num", "Y_num", "J"]].to_numpy(float)
    C = (C - C.mean(0)) / C.std(0)
    lab = d["bin"].to_numpy(int)
    D = ((C[:, None, :] - C[None, :, :]) ** 2).sum(-1)
    np.fill_diagonal(D, np.inf)
    nb = np.argsort(D, axis=1, kind="stable")[:, :5]
    sc = lambda l: float(np.mean(l[nb] == l[:, None]) * 100)
    beob = sc(lab)
    perms = np.array([sc(rng.permutation(lab)) for _ in range(500)])

    ax.hist(perms, bins=22, color=HELL, edgecolor="white", linewidth=0.6)
    ax.axvline(beob, color=ECNURED, linewidth=3, zorder=5)
    ax.annotate(f"tatsächlich\nbeobachtet:\n{beob:.1f} %".replace(".", ","),
                xy=(beob, ax.get_ylim()[1] * 0.62),
                xytext=(beob - 3.2, ax.get_ylim()[1] * 0.62),
                ha="right", va="center", fontsize=13, color=ECNURED, weight="bold")
    ax.annotate("500-mal dieselben Belege,\nSchreibungen zufällig vertauscht",
                xy=(perms.mean(), ax.get_ylim()[1] * 0.80), ha="center",
                fontsize=11.5, color=GRAU)
    ax.set_xlim(44, 86)
    ax.set_title(f"{titel}\n{len(d)} Belege", fontsize=14, color="#333333", pad=10)
    ax.set_xlabel("Nachbarn mit derselben Schreibung (%)", fontsize=12.5)
    ax.set_yticks([])
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    print(f"{v}: N={len(d)} beobachtet {beob:.1f} % | Zufall "
          f"{perms.mean():.1f} % ({perms.min():.1f}–{perms.max():.1f}), "
          f"keine von 500 erreicht den Wert: {(perms>=beob).sum()==0}")

fig.tight_layout()
fig.savefig(OUT, dpi=130, facecolor="white")
print("geschrieben:", OUT)
