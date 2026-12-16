"""Manipulateur de graphique : une même donnée, plusieurs interprétations.

Lancer : streamlit run app.py
Idée : on règle les paramètres qui font changer le message (indicateur, période, axe, année de base)
et un audit d'intégrité dit ce que ce réglage fait croire au lecteur.
"""
import os

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "owid_co2.csv")
URL = "https://nyc3.digitaloceanspaces.com/owid-public/data/co2/owid-co2-data.csv"

st.set_page_config(page_title="Manipuler un graphique CO₂", layout="wide")

NAMES = {
    "France": "France", "Germany": "Allemagne", "United Kingdom": "Royaume-Uni", "Italy": "Italie",
    "Spain": "Espagne", "Belgium": "Belgique", "Netherlands": "Pays-Bas", "Switzerland": "Suisse",
    "Poland": "Pologne", "Sweden": "Suède",
}
fn = lambda c: NAMES.get(c, c)

INDICATORS = {
    "Émissions sur le territoire (Mt CO₂)": ("co2", "Mt CO₂"),
    "Émissions par habitant (t CO₂/hab.)": ("co2_per_capita", "t CO₂ par habitant"),
    "Émissions de consommation (Mt CO₂, 1990–2024, ~120 pays)": ("consumption_co2", "Mt CO₂"),
    "Consommation par habitant (t CO₂/hab., 1990–2024)": ("consumption_co2_per_capita", "t CO₂ par habitant"),
}
COLORS = ["#1b6ca8", "#d95f02", "#7570b3", "#1b9e77", "#e7298a", "#66a61e", "#a6761d", "#666666"]


@st.cache_data(show_spinner="Chargement des données…")
def load():
    src = CSV if os.path.exists(CSV) else URL
    d = pd.read_csv(src)
    return d[d.iso_code.notna()].copy()  # pays réels seulement : on exclut les agrégats


df = load()
all_countries = sorted(df.country.unique(), key=lambda c: fn(c))
fr_fmt = lambda x, d=1: f"{x:,.{d}f}".replace(",", " ").replace(".", ",")

# ------------------------------------------------------------------ barre latérale
st.sidebar.header("Réglages")
default = [c for c in ["France", "Germany", "United Kingdom", "Spain", "Poland"] if c in all_countries]
chosen = st.sidebar.multiselect("Pays", all_countries, default=default, format_func=fn)
ind_label = st.sidebar.selectbox("Indicateur", list(INDICATORS))
col, unit = INDICATORS[ind_label]
y_min, y_max = int(df.year.min()), int(df.year.max())
period = st.sidebar.slider("Période", 1950, y_max, (1990, y_max))
mode = st.sidebar.radio("Représentation", ["Valeurs brutes", "Indice (base 100)"])
base_year = st.sidebar.slider("Année de base (indice)", period[0], period[1], period[0],
                              disabled=(mode != "Indice (base 100)"))
axis = st.sidebar.radio("Axe vertical", ["Depuis zéro", "Ajusté aux données (tronqué)"])
scale = st.sidebar.radio("Échelle", ["Linéaire", "Logarithmique"])

# ------------------------------------------------------------------ en-tête
st.title("Une même donnée, plusieurs interprétations")
st.caption("Émissions de CO₂ — France et voisins européens. Changez un réglage : le message du graphique change, "
           "pas les données.")

if not chosen:
    st.info("Choisissez au moins un pays dans la barre latérale.")
    st.stop()

# ------------------------------------------------------------------ données du graphique
sub = df[df.country.isin(chosen) & df.year.between(*period)][["country", "year", col]].dropna()
wide = sub.pivot(index="year", columns="country", values=col)
if wide.empty:
    st.warning("Cet indicateur n'a aucune valeur pour ces pays et cette période "
               "(la consommation s'arrête en 2024).")
    st.stop()

plot = wide.copy()
if mode == "Indice (base 100)":
    if base_year in plot.index:
        plot = plot / plot.loc[base_year] * 100
        y_title = f"Indice (base 100 en {base_year})"
    else:
        st.warning(f"Pas de valeur en {base_year} pour certains pays : l'indice est calculé là où c'est possible.")
        y_title = f"Indice (base 100 en {base_year})"
else:
    y_title = unit

fig = go.Figure()
for i, c in enumerate(plot.columns):
    s = plot[c].dropna()
    fig.add_trace(go.Scatter(x=s.index, y=s.values, mode="lines", name=fn(c),
                             line=dict(color=COLORS[i % len(COLORS)], width=3 if c == "France" else 2),
                             hovertemplate=f"{fn(c)} · %{{x}} : %{{y:.1f}}<extra></extra>"))
fig.update_layout(height=470, margin=dict(l=10, r=10, t=10, b=10), yaxis_title=y_title, xaxis_title="Année",
                  legend=dict(orientation="h", y=-0.2), template="simple_white")
if scale == "Logarithmique":
    fig.update_yaxes(type="log")
elif axis == "Depuis zéro":
    fig.update_yaxes(rangemode="tozero")
else:
    fig.update_yaxes(rangemode="normal")
st.plotly_chart(fig, width="stretch")
st.caption("Source : Our World in Data (Global Carbon Project). CO₂ fossile et industriel, hors changement d'usage des sols.")

# ------------------------------------------------------------------ ce que le réglage fait dire
left, right = st.columns(2)
with left:
    st.subheader("Ce que ce graphique fait dire")
    first, last = wide.index.min(), wide.index.max()
    rows = []
    for c in wide.columns:
        s = wide[c].dropna()
        if len(s) >= 2:
            rows.append({"Pays": fn(c), "Début": int(s.index.min()), "Fin": int(s.index.max()),
                         "Variation (%)": (s.iloc[-1] / s.iloc[0] - 1) * 100})
    if rows:
        t = pd.DataFrame(rows).sort_values("Variation (%)")
        best, worst = t.iloc[0], t.iloc[-1]
        st.write(f"Sur la fenêtre choisie, **{best['Pays']}** affiche la plus forte baisse "
                 f"({fr_fmt(best['Variation (%)'], 0)} %) et **{worst['Pays']}** la plus faible variation "
                 f"({fr_fmt(worst['Variation (%)'], 0)} %).")
        t["Variation (%)"] = t["Variation (%)"].map(lambda v: fr_fmt(v, 1))
        st.dataframe(t, hide_index=True, width="stretch")

with right:
    st.subheader("Audit d'intégrité")
    warns, oks = [], []
    if mode == "Valeurs brutes" and axis != "Depuis zéro" and scale == "Linéaire":
        warns.append("**Axe tronqué** : l'axe ne part pas de zéro, les variations paraissent plus grandes qu'elles "
                     "ne le sont (règle 17).")
    elif scale == "Linéaire":
        oks.append("Axe vertical depuis zéro (règle 17).")
    if scale == "Logarithmique":
        warns.append("**Échelle logarithmique** : une même pente signifie un même taux de croissance, pas le même "
                     "nombre de tonnes. À signaler au lecteur (règle 3).")
    if period[1] - period[0] < 10:
        warns.append(f"**Fenêtre courte** ({period[1] - period[0]} ans) : une variation ponctuelle (2020, la crise "
                     "sanitaire) peut passer pour une tendance.")
    if len(chosen) > 6:
        warns.append("**Trop de séries** : au-delà de 6 courbes, la lecture se dégrade (règle 11).")
    if mode == "Indice (base 100)":
        warns.append(f"**Année de base {base_year}** : l'indice impose un point de départ. Voir le test ci-dessous.")
    if "consumption" in col:
        warns.append("**Données de consommation** : disponibles seulement de 1990 à 2024 et pour une partie des "
                     "pays.")
    if ind_label.startswith("Émissions par habitant") and any(
            df[(df.country == c) & (df.year == y_max)].population.iloc[0] < 5e6 for c in chosen
            if not df[(df.country == c) & (df.year == y_max)].empty):
        warns.append("**Petit pays** : une moyenne par habitant sur une petite population peut être dominée par "
                     "quelques gros émetteurs industriels.")
    for w in warns:
        st.warning(w)
    for o in oks:
        st.success(o)
    if not warns:
        st.success("Aucun risque majeur détecté par cet audit (il ne remplace pas votre jugement).")

# ------------------------------------------------------------------ test de l'année de base
st.subheader("Le classement résiste-t-il au choix de l'année de base ?")
bases = [b for b in [1990, 2000, 2005, 2010, 2015] if y_min <= b < y_max]
tbl = {}
end = y_max if col in ("co2", "co2_per_capita") else 2024
piv = df[df.country.isin(chosen)].pivot(index="year", columns="country", values=col)
for b in bases:
    if b in piv.index and end in piv.index:
        tbl[f"depuis {b}"] = (piv.loc[end] / piv.loc[b] - 1) * 100
if tbl:
    res = pd.DataFrame(tbl).dropna(how="all")
    ranks = res.rank(method="min")
    ranks.columns = [f"rang {c}" for c in ranks.columns]
    out = pd.concat([res.round(1), ranks.astype("Int64")], axis=1)
    out.index = [fn(c) for c in out.index]
    st.dataframe(out, width="stretch")
    span = ranks.max(axis=1) - ranks.min(axis=1)
    if len(span) and span.max() >= 3:
        mover = fn(span.idxmax())
        st.error(f"Le rang de **{mover}** varie de {int(span.max())} places selon l'année de base : "
                 "l'affirmation « meilleur élève » dépend du choix du point de départ.")
    else:
        st.info("Le classement est assez stable selon l'année de base pour ces pays.")
    st.caption(f"Variation en %, jusqu'en {end}. Rang 1 = plus forte baisse.")
else:
    st.info("Pas assez de données pour ce test avec cet indicateur.")
