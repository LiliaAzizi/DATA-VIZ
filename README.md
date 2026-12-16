# Une même donnée, plusieurs interprétations : le CO₂ de la France et de ses voisins

Exercice de Data Visualization. Données : [Our World in Data, CO₂ data](https://github.com/owid/co2-data). Grille de lecture : les [25 règles GoldenViz](https://goldenviz.org/fr/).

## Problématique et thèse

> Quels pays contribuent le plus aux émissions de CO₂, et comment notre interprétation change-t-elle selon les indicateurs et les représentations graphiques utilisés ?

Ma thèse : **un graphique peut être exact point par point et pourtant fabriquer une conclusion.** Pour le montrer, je ne compare pas les géants (Chine, États-Unis, Inde) : je me place à l'échelle de la France et de dix pays européens voisins, où les écarts sont plus fins et donc plus faciles à manipuler sans que personne ne s'en aperçoive.

**[À COMPLÉTER : en deux ou trois phrases, pourquoi vous avez voulu vous placer du point de vue de la France (votre expérience, ce qui vous a surpris, ce qui vous semble mal compris dans le débat public).]**

### En bref

| Question posée aux données | Réponse |
|---|---|
| La France est-elle un « bon élève » depuis 1990 ? | Troisième sur dix (−35 %). |
| … et depuis 2005 ? | Quatrième (−39 %). L'Espagne passe de la dernière à la deuxième place. |
| Ses émissions « s'effondrent-elles » ? | −19 % entre 2019 et 2025 si l'on regarde six ans avec un axe tronqué, −35 % depuis 1990 si l'on prend le recul. |
| La France est-elle sobre par habitant ? | 4,4 t sur son territoire, 6,6 t en consommation (2022). |

## 1. Données et préparation

- `owid_co2.csv` : 56 269 lignes, 79 colonnes, de 1750 à 2025.
- **Les agrégats sont exclus.** Le fichier mélange pays et regroupements (`World`, `Europe`, `OECD (GCP)`…). Je ne garde que les lignes avec un code ISO.
- **Territoire ou consommation.** `co2` compte ce qui est émis *sur* le territoire. `consumption_co2` compte ce que *consomment* les habitants, y compris les produits importés. Cette seconde série n'existe que de 1990 à 2024 et pour environ 120 pays ; c'est pourquoi la comparaison porte sur 2022.
- Périmètre : CO₂ fossile et industriel, hors usage des sols et hors autres gaz à effet de serre.
- Pays étudiés : France, Allemagne, Royaume-Uni, Italie, Espagne, Belgique, Pays-Bas, Suisse, Pologne, Suède.

## 2. Trois manipulations, une même donnée

### 2.1 L'année de base décide du « bon élève »

![Année de base](figures/01_manip_annee_de_base.png)

Le panneau de gauche prend 1990 comme référence, celui de droite 2005. Chaque barre est exacte, mais :

- l'Espagne est dernière depuis 1990 (−7 %) et deuxième depuis 2005 (−43 %) ;
- l'Allemagne est deuxième depuis 1990 (−46 %) et sixième depuis 2005 (−34 %) ;
- la France reste dans le groupe de tête dans les deux cas (3ᵉ puis 4ᵉ), ce qui est un résultat plus solide que les deux précédents.

Rien dans ces graphiques ne dit pourquoi une base serait meilleure qu'une autre. 1990 est la référence usuelle du protocole de Kyoto, 2005 celle de certains objectifs européens plus récents (notamment sur le marché du carbone) : choisir l'une ou l'autre revient à choisir le récit.

### 2.2 L'axe et la fenêtre

![Axe et fenêtre](figures/02_manip_axe_fenetre.png)

Les trois panneaux montrent la même série française.

- **A** (2019–2025, axe tronqué) donne l'impression d'une chute libre.
- **B** (même période, axe depuis zéro) montre une baisse réelle, mais modérée.
- **C** (1990–2025) montre ce qui se passe vraiment : un plateau jusqu'au milieu des années 2000, puis une décroissance.

Dans le panneau A, 2020 paraît être un effondrement (environ −11 % par rapport à 2019) suivi d'un rebond : c'est la crise sanitaire, un événement ponctuel qui n'a rien d'une tendance.

### 2.3 L'indicateur : territoire ou consommation

![Indicateur](figures/03_manip_indicateur.png)

Sur son sol, la France émet 4,4 t de CO₂ par habitant en 2022 ; en consommation, 6,6 t, soit environ 48 % de plus. Le Royaume-Uni et l'Allemagne suivent la même logique. La Pologne fait le contraire : elle émet un peu plus qu'elle ne consomme (8,2 t contre 7,8 t).

Le même pays est donc « vertueux » ou non selon la question que l'on pose : *qu'est-ce qui est émis chez nous ?* ou *qu'est-ce que nous consommons ?*

## 3. Versions corrigées

### 3.1 Les deux années de base sur un seul graphique

![Années de base corrigé](figures/04_corrige_annees_de_base.png)

Au lieu de choisir une base, on montre les deux et on laisse voir l'écart. Plus le trait gris est long, plus le résultat dépend du choix : 35 points d'écart pour l'Espagne, 12 pour l'Allemagne, 3 pour la France.

### 3.2 Territoire et consommation côte à côte

![Territoire vs consommation](figures/05_corrige_territoire_vs_consommation.png)

La plupart des pays européens consomment plus qu'ils n'émettent chez eux. Deux cas ressortent : la Belgique (+10,0 t) et la Suisse (+10,5 t). Ces écarts sont très supérieurs aux autres, ce qui peut tenir à des effets de commerce et de logistique propres à de petites économies très ouvertes. Je les signale sans les expliquer : le jeu de données ne permet pas de trancher.

### 3.3 Règles GoldenViz appliquées

| N° | Règle | Où et comment |
|---|---|---|
| 1 | Titre clair | Chaque titre énonce le message (« le classement change avec l'année de base ») plutôt qu'un simple sujet. |
| 2 | Étiquettes d'axes | Chaque axe nomme sa grandeur : « Variation des émissions de CO₂ (%) », « t CO₂ par habitant ». |
| 3 | Unités et échelle | Mt, t par habitant et % sont indiqués ; l'échelle est linéaire partout dans les figures. |
| 5 | Contexte d'annotation | Figure 3.1 : la flèche sur l'Espagne donne les deux valeurs qui font basculer le message. |
| 10 | Éviter le chartjunk | Pas de grille ni de cadre superflus ; l'axe est retiré quand les valeurs sont écrites. |
| 11 | Trop de catégories | Dix pays maximum, une seule courbe mise en avant par figure. |
| 12 | Trier les barres | Barres triées en 2.1 ; points triés en 3.1 et 3.2. |
| 14 | Précision décimale | Une décimale au plus, virgule française. |
| 17 | Échelle appropriée | Axe depuis zéro dans 2.2 B et C et dans 2.3 ; l'axe tronqué n'apparaît que dans le panneau A, présenté comme contre-exemple. |
| 18 | Type de graphique | Courbes pour une évolution, barres pour comparer, *dumbbell* pour comparer deux valeurs du même pays. |
| 24 | Cohérence des couleurs | France en bleu partout ; orange pour la consommation, gris foncé pour le territoire (figures 2.3 et 3.2) ; l'Espagne en violet dans la figure 2.1. |

Les règles 4, 6, 7, 8, 9, 13, 15, 16, 19 à 23 et 25 n'ont pas été mobilisées ici. La règle 6 (incertitude) aurait sa place : le fichier ne fournit aucun intervalle, ce que je signale dans les limites.

## 4. L'application Streamlit : manipuler le message

`app.py` permet de refaire soi-même les manipulations ci-dessus.

```bash
pip install -r requirements.txt
streamlit run app.py
```

- **Réglages** : pays, indicateur (territoire ou consommation, total ou par habitant), période, valeurs brutes ou indice base 100, année de base, axe depuis zéro ou tronqué, échelle linéaire ou logarithmique.
- **« Ce que ce graphique fait dire »** : résume en une phrase qui baisse le plus et qui baisse le moins pour le réglage choisi.
- **Audit d'intégrité** : avertit quand un réglage peut tromper (axe tronqué, fenêtre de moins de dix ans, échelle logarithmique, trop de courbes, données de consommation partielles).
- **Test de l'année de base** : calcule le rang de chaque pays pour plusieurs bases (1990, 2000, 2005, 2010, 2015) et signale quand un pays change d'au moins trois places.

L'audit repose sur des règles simples que j'ai fixées moi-même ; il ne remplace pas le regard critique du lecteur.

## 5. Limites de cette analyse

- **Un seul gaz.** Le CO₂ seul laisse de côté le méthane, le protoxyde d'azote et l'usage des sols.
- **Pas d'incertitude.** Aucun intervalle n'est fourni dans le fichier ; les valeurs récentes peuvent être révisées.
- **Consommation partielle.** Données seulement de 1990 à 2024 et pour une partie des pays.
- **Causes non testées.** Que l'Allemagne perde des places selon la base peut tenir à son histoire économique des années 1990 ; c'est une hypothèse, que je n'ai pas vérifiée avec ces données.
- **Échantillon choisi.** Dix pays européens : les conclusions ne se généralisent pas au reste du monde.

**[À COMPLÉTER : votre conclusion personnelle. Qu'est-ce que cet exercice a changé dans votre manière de lire un graphique dans la presse ? Un exemple vu récemment ?]**

## Structure du dépôt

```
├── README.md
├── analysis.py          # figures (matplotlib)
├── app.py               # application Streamlit
├── requirements.txt
├── owid_co2.csv         # données OWID
└── figures/
    ├── 01_manip_annee_de_base.png
    ├── 02_manip_axe_fenetre.png
    ├── 03_manip_indicateur.png
    ├── 04_corrige_annees_de_base.png
    ├── 05_corrige_territoire_vs_consommation.png
    └── chiffres_cles.csv
```

Reproduire les figures : `python analysis.py`.

Sources : Our World in Data d'après le Global Carbon Project (CC BY 4.0) ; Wajdi Ben Saad, *Les 25 règles d'or de la visualisation de données*, [goldenviz.org](https://goldenviz.org/fr/).
