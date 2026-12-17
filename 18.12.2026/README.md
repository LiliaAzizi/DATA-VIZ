# Une même donnée, plusieurs interprétations : le CO₂ de la France et de ses voisins européens

**Application interactive :** [Accéder à l'application Streamlit](https://data-viz-dnkztcrfchxeyalwoy5j4q.streamlit.app/)

**Dépôt GitHub :** [Consulter le projet](https://github.com/LiliaAzizi/DATA-VIZ/tree/main/18.12.2026)

## 1. Présentation du sujet

Un graphique permet de représenter des données et de faire ressortir certaines informations. Cependant, selon l'indicateur choisi, la période étudiée ou la manière de représenter les valeurs, l'interprétation peut être différente.

Dans ce projet, nous avons choisi d'étudier les émissions de CO₂ de la France et de neuf autres pays européens : l'Allemagne, le Royaume-Uni, l'Italie, l'Espagne, la Belgique, les Pays-Bas, la Suisse, la Pologne et la Suède.

L'objectif est de comprendre comment le choix des indicateurs et des représentations graphiques peut modifier notre perception des émissions de CO₂.

**Problématique :** Quels pays contribuent le plus aux émissions de CO₂, et comment notre interprétation change-t-elle selon les indicateurs et les représentations graphiques utilisés ?

## 2. Présentation des données

Les données utilisées proviennent de la base *Our World in Data*, disponible sur GitHub : [OWID CO₂ Data](https://github.com/owid/co2-data).

Le fichier contient 56 269 lignes et 79 colonnes, avec des données allant de 1750 à 2025.

Pour notre étude, nous avons retenu dix pays et écarté les lignes correspondant aux agrégats, afin de travailler uniquement sur les pays identifiés par leur code ISO.

Deux indicateurs principaux sont utilisés :

- **Les émissions territoriales (`co2`)** : elles correspondent aux émissions produites directement sur le territoire d'un pays.
- **Les émissions liées à la consommation (`consumption_co2`)** : elles prennent également en compte les émissions générées à l'étranger pour produire les biens et services consommés dans le pays.

La comparaison entre les émissions territoriales et celles liées à la consommation est réalisée sur l'année 2022. Cette année a été retenue car les données de consommation sont disponibles sur une période plus limitée que les données territoriales.

Le périmètre de l'étude concerne le CO₂ issu des énergies fossiles et des activités industrielles. Les autres gaz à effet de serre et les émissions liées à l'utilisation des sols ne sont pas inclus.

## 3. Première observation : le choix de l'année de référence

Le choix de l'année de départ influence directement les résultats d'une comparaison.

En prenant 1990 comme année de référence, la France se classe troisième parmi les dix pays étudiés en matière de baisse des émissions territoriales, avec une diminution de 35,48 % entre 1990 et 2025.

En prenant 2005 comme référence, elle passe à la quatrième place, avec une baisse de 38,76 %.

D'autres pays changent également de position. L'Espagne, par exemple, passe de la dernière place depuis 1990, avec une baisse de seulement 7,42 %, à la deuxième place depuis 2005, avec une diminution de 42,72 %.

L'Allemagne passe quant à elle de la deuxième place depuis 1990 (-45,63 %) à la sixième place depuis 2005 (-33,85 %).

Cela montre que le classement dépend en partie de la période choisie. Un pays peut sembler avoir de meilleurs résultats qu'un autre simplement parce que l'on ne commence pas la comparaison à la même date.

![Comparaison des résultats selon l'année de référence](figures/01_manip_annee_de_base.png)

## 4. Deuxième observation : l'influence de l'échelle et de la période

La manière de représenter l'axe vertical peut également modifier la perception d'une évolution.

Nous avons comparé trois représentations de l'évolution des émissions françaises :

- Une première représentation sur la période 2019-2025, avec un axe vertical tronqué.
- Une deuxième représentation sur la même période, mais avec un axe qui commence à zéro.
- Une troisième représentation sur une période plus longue, de 1990 à 2025.

Sur le premier graphique, la baisse semble particulièrement importante. L'axe tronqué accentue visuellement les variations et donne l'impression d'une chute très rapide.

Sur le deuxième graphique, avec un axe qui commence à zéro, la diminution paraît moins spectaculaire. Elle reste réelle, mais son ampleur est davantage remise en perspective.

Enfin, le troisième graphique permet de prendre du recul. On observe une évolution plus longue, avec une période de hausse et de fluctuations avant une baisse progressive des émissions.

On remarque également une baisse en 2020, dans le contexte de la crise sanitaire. Cet événement doit être replacé dans l'évolution générale plutôt que considéré isolément.

Les trois graphiques utilisent les mêmes données, mais leur présentation ne donne pas la même impression au lecteur. Cela montre l'importance du choix de l'échelle et de la période étudiée.

![Influence de l'axe et de la période sur la lecture du graphique](figures/02_manip_axe_fenetre.png)

## 5. Troisième observation : émissions territoriales et émissions liées à la consommation

Comparer les émissions territoriales et celles liées à la consommation permet d'avoir une vision différente de la contribution d'un pays aux émissions de CO₂.

En 2022, la France émet environ 4,45 tonnes de CO₂ par habitant selon l'indicateur territorial, contre 6,57 tonnes selon l'indicateur lié à la consommation. Cela représente un écart d'environ 48 %.

Cette différence s'explique notamment par le fait que l'indicateur lié à la consommation prend en compte les émissions produites à l'étranger pour fabriquer les biens et services consommés en France.

On retrouve une tendance similaire pour le Royaume-Uni et l'Allemagne :

- Royaume-Uni : 4,55 tonnes par habitant sur le territoire contre 7,33 tonnes selon la consommation.
- Allemagne : 7,97 tonnes par habitant sur le territoire contre 9,98 tonnes selon la consommation.

La situation est différente pour la Pologne : ses émissions territoriales atteignent 8,20 tonnes par habitant, contre 7,80 tonnes pour les émissions liées à la consommation.

Le choix de l'indicateur peut donc modifier la comparaison entre les pays. Se limiter aux émissions territoriales ne permet pas de prendre en compte toutes les émissions associées à la consommation d'un pays.

![Comparaison entre les émissions territoriales et celles liées à la consommation](figures/03_manip_indicateur.png)

## 6. Amélioration des visualisations avec GoldenViz

Après avoir observé les différences d'interprétation, nous avons repris les graphiques en nous appuyant sur plusieurs recommandations du référentiel [GoldenViz](https://goldenviz.org/fr/).

L'objectif était de rendre les visualisations plus faciles à lire et de limiter les risques de mauvaise interprétation.

Voici les principales règles appliquées :

| Règle GoldenViz | Amélioration apportée |
|---|---|
| Règle 1 – Donner un titre clair | Les titres précisent le sujet et l'information représentée. |
| Règle 2 – Étiqueter les axes | Les axes indiquent clairement les variables utilisées. |
| Règle 3 – Indiquer les unités | Les unités sont précisées pour faciliter la lecture des valeurs. |
| Règle 5 – Ajouter du contexte | Des annotations permettent de mieux comprendre certaines évolutions. |
| Règle 10 – Éviter les éléments inutiles | Les éléments décoratifs qui n'apportent pas d'information ont été limités. |
| Règle 11 – Limiter le nombre de catégories | Le nombre de pays représentés est maîtrisé pour éviter de surcharger les graphiques. |
| Règle 12 – Trier les barres | Les pays sont classés pour faciliter les comparaisons. |
| Règle 14 – Adapter la précision | Le nombre de décimales est limité pour rendre les résultats plus lisibles. |
| Règle 17 – Choisir une échelle adaptée | Les axes sont choisis pour représenter les écarts sans exagérer les variations. |
| Règle 18 – Choisir le bon type de graphique | Le type de graphique est adapté à l'information à comparer. |
| Règle 24 – Garder des couleurs cohérentes | Les couleurs utilisées permettent de repérer plus facilement les pays et les indicateurs. |

### 6.1 Comparaison avec les graphiques corrigés

Les graphiques corrigés permettent de mieux comparer les pays et de limiter les effets visuels liés aux choix de représentation.

Le premier graphique reprend la comparaison des années de référence. Il présente les deux périodes sur une même visualisation, ce qui permet de mieux observer les changements de classement.

![Graphique corrigé sur les années de référence](figures/04_corrige_annees_de_base.png)

Le deuxième graphique compare les émissions territoriales et celles liées à la consommation pour les pays disposant des données nécessaires. Il met en évidence les écarts entre les deux indicateurs.

On observe notamment des écarts importants pour la Belgique (+10,05 tonnes par habitant) et la Suisse (+10,48 tonnes par habitant). Ces différences montrent que les émissions associées à la consommation peuvent être nettement supérieures aux émissions produites directement sur le territoire. Les données permettent de constater ces écarts, mais ne suffisent pas à elles seules à en expliquer les causes.

![Graphique corrigé sur les émissions territoriales et celles liées à la consommation](figures/05_corrige_territoire_vs_consommation.png)

## 7. Application interactive

Pour aller plus loin, nous avons développé une application interactive avec Streamlit. Elle permet de modifier les paramètres d'une visualisation et d'observer comment ces changements influencent l'interprétation des données.

L'utilisateur peut notamment choisir :

- Les pays à comparer.
- Le type d'émissions : territoriales ou liées à la consommation.
- Les valeurs totales ou les émissions par habitant.
- La période étudiée.
- Les valeurs brutes ou un indice en base 100.
- L'année de référence.
- Le type d'axe : à partir de zéro ou tronqué.
- Une échelle linéaire ou logarithmique.

L'application propose également une phrase de synthèse intitulée « Ce que ce graphique fait dire », qui résume les principales évolutions observées.

Un audit d'intégrité accompagne les graphiques. Il signale certains choix pouvant influencer la lecture, par exemple un axe tronqué, une période trop courte, une échelle logarithmique, un nombre trop important de courbes ou des données de consommation incomplètes.

Un test complémentaire permet de comparer les classements obtenus avec plusieurs années de référence : 1990, 2000, 2005, 2010 et 2015. Une alerte est affichée lorsqu'un pays change de trois places ou plus.

Cet audit repose sur des règles simples définies pour le projet. Il sert à attirer l'attention sur certains risques, mais ne remplace pas l'analyse critique de la personne qui consulte le graphique.

## 8. Conclusion

Ce projet montre qu'une même base de données peut conduire à des interprétations différentes selon la manière dont elle est exploitée et représentée.

Le choix de l'année de référence peut modifier le classement des pays. L'échelle utilisée peut accentuer ou atténuer visuellement une baisse. Enfin, le choix entre les émissions territoriales et celles liées à la consommation donne une vision différente de la contribution d'un pays aux émissions de CO₂.

Il est donc important de ne pas se limiter à la lecture d'un graphique. Il faut également s'intéresser à la période étudiée, aux indicateurs utilisés, aux unités et aux choix de représentation.

L'objectif n'est pas seulement de produire un graphique exact, mais aussi de s'assurer qu'il transmet une information compréhensible et qu'il ne conduit pas à une conclusion trompeuse.

## Sources

- [Our World in Data – CO₂ and Greenhouse Gas Emissions](https://github.com/owid/co2-data)
- [GoldenViz – Référentiel de bonnes pratiques en datavisualisation](https://goldenviz.org/fr/)
- [Application interactive – Streamlit](https://data-viz-dnkztcrfchxeyalwoy5j4q.streamlit.app/)
- [Dépôt GitHub du projet](https://github.com/LiliaAzizi/DATA-VIZ/tree/main/18.12.2026)
