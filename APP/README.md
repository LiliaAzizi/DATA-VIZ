# Profils énergétiques des départements

Application Streamlit révisée avec priorité à la justesse statistique.

## Points principaux
- La consommation moyenne par point de livraison est calculée séparément pour le gaz ou l’électricité. Les dénominateurs ne sont jamais additionnés entre filières.
- Les comparaisons temporelles ne franchissent pas les ruptures 2015 et 2018. Les variations aux années de rupture sont laissées manquantes.
- Le département choisi est entouré en rouge sur la carte et ajouté au classement même hors du top N.
- Les valeurs sont inscrites uniquement sur les barres du classement.
- Les six graphiques ont une phrase descriptive dynamique calculée sur les données filtrées.
- L’histogramme utilise des bornes explicites et positionne le département choisi.
- Le plafonnement cartographique au 95e centile concerne uniquement la couleur; les valeurs exactes restent au survol.

## Exécution
```bash
python -m venv .venv
# Windows : .venv\Scripts\activate
# Linux/macOS : source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Le fond de carte `data/departements.geojson` est récupéré automatiquement au premier lancement si absent. Le CSV fourni est déjà placé dans `data/`.

## Tests
```bash
pytest -q
```
Les tests couvrent notamment le refus d’une moyenne mixte gaz + électricité et les ruptures temporelles.
