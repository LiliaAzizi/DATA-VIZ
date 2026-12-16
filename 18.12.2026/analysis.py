"""Une même donnée, plusieurs interprétations — la France et ses voisins européens.

Thèse : un graphique peut être exact point par point et pourtant mener à des conclusions
opposées. On le montre avec trois manipulations (année de base, axe/fenêtre, indicateur),
puis on propose des versions corrigées (règles GoldenViz).

Exécution : python analysis.py   (lit owid_co2.csv, écrit figures/*.png et figures/chiffres_cles.csv)
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)
SRC = "Source : Our World in Data (Global Carbon Project), owid_co2.csv"

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})

# Rôles de couleur, constants dans tout le projet (règle 24)
C_FR = "#1b6ca8"      # la France
C_FLIP = "#d95f02"    # indicateur : émissions de consommation
C_SPAIN = "#7570b3"   # le cas qui « bascule » dans la figure sur l'année de base
C_GREY = "#9a9a9a"    # les autres pays
C_TERR = "#4d4d4d"    # indicateur : émissions du territoire

NAMES = {
    "France": "France", "Germany": "Allemagne", "United Kingdom": "Royaume-Uni", "Italy": "Italie",
    "Spain": "Espagne", "Belgium": "Belgique", "Netherlands": "Pays-Bas", "Switzerland": "Suisse",
    "Poland": "Pologne", "Sweden": "Suède",
}
COUNTRIES = list(NAMES)
fn = lambda c: NAMES.get(c, c)


def fr(x, d=0):
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


df = pd.read_csv(os.path.join(HERE, "owid_co2.csv"))
eu = df[df.country.isin(COUNTRIES)]
tot = eu.pivot(index="year", columns="country", values="co2")
pc = eu.pivot(index="year", columns="country", values="co2_per_capita")
YEAR = int(tot.dropna(how="all").index.max())  # 2025

chg = lambda a, b: (tot.loc[b] / tot.loc[a] - 1) * 100
c90, c05 = chg(1990, YEAR), chg(2005, YEAR)

# ======================================================================
# MANIPULATION 1 — L'année de base décide du « bon élève »
# ======================================================================
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
for ax, s, base in [(axes[0], c90, 1990), (axes[1], c05, 2005)]:
    s = s.sort_values()
    colors = [C_FR if c == "France" else C_SPAIN if c == "Spain" else C_GREY for c in s.index]
    ax.barh([fn(c) for c in s.index], s.values, color=colors)
    for i, v in enumerate(s.values):
        ax.text(v - 1, i, f"{fr(v, 0)} %", va="center", ha="right", fontsize=9)
    ax.set_xlim(-60, 0)
    ax.set_title(f"Variation depuis {base}", loc="left", fontsize=11, fontweight="bold")
    ax.set_xlabel("Variation des émissions de CO₂ (%)")
fig.suptitle(f"Même pays, mêmes données : le classement change avec l'année de base ({YEAR})", x=0.01, ha="left",
             fontsize=14, fontweight="bold")
fig.text(0.01, 0.01, f"CO₂ fossile et industriel du territoire. {SRC}", fontsize=8, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 0.94))
fig.savefig(f"{OUT}/01_manip_annee_de_base.png", dpi=150)
plt.close(fig)

# ======================================================================
# MANIPULATION 2 — Axe tronqué et fenêtre courte
# ======================================================================
fr_s = tot["France"].dropna()
fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
w = fr_s.loc[2019:YEAR]
axes[0].plot(w.index, w.values, color=C_FR, lw=2.5, marker="o")
axes[0].set_ylim(w.min() - 5, w.max() + 5)
axes[0].set_title("A. 2019–2025, axe tronqué", fontsize=11)
axes[1].plot(w.index, w.values, color=C_FR, lw=2.5, marker="o")
axes[1].set_ylim(0, w.max() * 1.1)
axes[1].set_title("B. 2019–2025, axe depuis zéro", fontsize=11)
w2 = fr_s.loc[1990:YEAR]
axes[2].plot(w2.index, w2.values, color=C_FR, lw=2.5)
axes[2].set_ylim(0, w2.max() * 1.1)
axes[2].set_title("C. 1990–2025, axe depuis zéro", fontsize=11)
for a in axes:
    a.set_ylabel("Mt CO₂")
fig.suptitle("Émissions de la France : « chute libre », baisse nette ou baisse progressive ?", x=0.01, ha="left",
             fontsize=14, fontweight="bold")
fig.text(0.01, 0.01, f"Mêmes données dans les trois panneaux. {SRC}", fontsize=8, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 0.92))
fig.savefig(f"{OUT}/02_manip_axe_fenetre.png", dpi=150)
plt.close(fig)
d_short = (fr_s[YEAR] / fr_s[2019] - 1) * 100

# ======================================================================
# MANIPULATION 3 — L'indicateur : territoire ou consommation
# ======================================================================
Y_C = 2022  # dernière année avec consommation pour la plupart des pays
cons = eu[eu.year == Y_C].set_index("country")
cons = cons[cons.consumption_co2_per_capita.notna()]
sel = ["France", "Germany", "United Kingdom", "Poland"]
fig, ax = plt.subplots(figsize=(9, 5))
x = np.arange(len(sel))
w_ = 0.38
ax.bar(x - w_ / 2, cons.loc[sel, "co2_per_capita"], w_, color=C_TERR, label="Émissions sur le territoire")
ax.bar(x + w_ / 2, cons.loc[sel, "consumption_co2_per_capita"], w_, color=C_FLIP, label="Émissions de consommation")
for xi, v in zip(x - w_ / 2, cons.loc[sel, "co2_per_capita"]):
    ax.text(xi, v + 0.15, fr(v, 1), ha="center", fontsize=9)
for xi, v in zip(x + w_ / 2, cons.loc[sel, "consumption_co2_per_capita"]):
    ax.text(xi, v + 0.15, fr(v, 1), ha="center", fontsize=9)
ax.set_xticks(x, [fn(c) for c in sel])
ax.set_ylabel("t CO₂ par habitant")
ax.set_ylim(0, 12)
ax.legend(frameon=False, loc="upper right")
ax.set_title(f"La France paraît sobre sur son sol, beaucoup moins par sa consommation ({Y_C})", loc="left",
             fontsize=12, fontweight="bold")
fig.text(0.01, 0.01, f"{SRC}", fontsize=8, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{OUT}/03_manip_indicateur.png", dpi=150)
plt.close(fig)

# ======================================================================
# VERSIONS CORRIGÉES
# ======================================================================
# 4 — Dumbbell : les deux bases côte à côte, aucune n'est cachée
d = pd.DataFrame({"b90": c90, "b05": c05}).sort_values("b90")
fig, ax = plt.subplots(figsize=(9.5, 5.5))
for i, (c, r) in enumerate(d.iterrows()):
    ax.plot([r.b90, r.b05], [i, i], color="#cfcfcf", lw=3, zorder=1)
    ax.scatter(r.b90, i, s=70, color=C_GREY if c != "France" else C_FR, edgecolor="white", zorder=2)
    ax.scatter(r.b05, i, s=70, facecolor="white", edgecolor=C_GREY if c != "France" else C_FR, lw=2, zorder=2)
ax.set_yticks(range(len(d)), [fn(c) for c in d.index])
for lab in ax.get_yticklabels():
    if lab.get_text() == "France":
        lab.set_fontweight("bold")
ax.axvline(0, color="#333", lw=0.8)
ax.set_xlim(-55, 5)
ax.set_xlabel("Variation des émissions de CO₂ jusqu'en 2025 (%)")
ax.scatter([], [], s=70, color="#555", label="depuis 1990 (point plein)")
ax.scatter([], [], s=70, facecolor="white", edgecolor="#555", lw=2, label="depuis 2005 (point creux)")
ax.legend(frameon=False, loc="lower right")
sp = d.loc["Spain"]
i_sp = list(d.index).index("Spain")
ax.annotate(f"Espagne : {fr(sp.b90, 0)} % depuis 1990,\n{fr(sp.b05, 0)} % depuis 2005", xy=(sp.b05 - 0.8, i_sp - 0.1),
            xytext=(-54, i_sp - 1.15), arrowprops=dict(arrowstyle="->", color="#555"), fontsize=9)
ax.set_title("Deux années de base, un seul graphique : on voit ce que chacune cache", loc="left", fontsize=12,
             fontweight="bold")
fig.text(0.01, 0.01, f"CO₂ fossile et industriel du territoire. {SRC}", fontsize=8, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{OUT}/04_corrige_annees_de_base.png", dpi=160)
plt.close(fig)

# 5 — Dumbbell territoire / consommation, tous pays avec données
cc = cons[["co2_per_capita", "consumption_co2_per_capita"]].copy()
cc["ecart"] = cc.consumption_co2_per_capita - cc.co2_per_capita
cc = cc.sort_values("ecart")
fig, ax = plt.subplots(figsize=(9.5, 5.5))
for i, (c, r) in enumerate(cc.iterrows()):
    ax.plot([r.co2_per_capita, r.consumption_co2_per_capita], [i, i], color="#cfcfcf", lw=3, zorder=1)
    ax.scatter(r.co2_per_capita, i, s=70, color=C_TERR, zorder=2)
    ax.scatter(r.consumption_co2_per_capita, i, s=70, color=C_FLIP, zorder=2)
    ax.text(max(r.co2_per_capita, r.consumption_co2_per_capita) + 0.25, i,
            f"{'+' if r.ecart > 0 else ''}{fr(r.ecart, 1)} t", va="center", fontsize=9, color="#444")
ax.set_yticks(range(len(cc)), [fn(c) for c in cc.index])
for lab in ax.get_yticklabels():
    if lab.get_text() == "France":
        lab.set_fontweight("bold")
ax.set_xlim(0, cc.max().max() + 2)
ax.set_xlabel("t CO₂ par habitant")
ax.scatter([], [], s=70, color=C_TERR, label="Sur le territoire")
ax.scatter([], [], s=70, color=C_FLIP, label="Selon la consommation")
ax.legend(frameon=False, loc="lower right")
ax.set_title(f"Importateurs et exportateurs d'émissions en Europe ({Y_C})", loc="left", fontsize=12,
             fontweight="bold")
fig.text(0.01, 0.01, f"L'écart est la différence consommation − territoire. {SRC}", fontsize=8, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{OUT}/05_corrige_territoire_vs_consommation.png", dpi=160)
plt.close(fig)

# ----------------------------------------------------------------- chiffres clés
rows = []
for c in COUNTRIES:
    rows.append({
        "pays": c,
        "co2_1990_Mt": tot.loc[1990, c], "co2_2005_Mt": tot.loc[2005, c], f"co2_{YEAR}_Mt": tot.loc[YEAR, c],
        "var_1990_pct": c90[c], "var_2005_pct": c05[c],
        f"co2_pc_{Y_C}": cons.loc[c, "co2_per_capita"] if c in cons.index else np.nan,
        f"conso_pc_{Y_C}": cons.loc[c, "consumption_co2_per_capita"] if c in cons.index else np.nan,
    })
pd.DataFrame(rows).round(2).to_csv(f"{OUT}/chiffres_cles.csv", index=False)
print("Rang France (1990-base, 1=plus forte baisse):", int(c90.rank().loc["France"]), "| base 2005:", int(c05.rank().loc["France"]))
print("Rang Espagne 1990:", int(c90.rank().loc["Spain"]), "| 2005:", int(c05.rank().loc["Spain"]))
print("France 2019->2025 %:", round(d_short, 1), "| 1990->2025 %:", round(c90["France"], 1))
print(cc.round(2))
