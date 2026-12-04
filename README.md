# projet-final-mlops

## Données

Jeu **Heart Failure Clinical Records** (UCI) :

- **Lignes :** 299 patients, 12 variables
- **Cible :** `DEATH_EVENT` (1 = décès pendant le suivi)
- **Cas positifs :** 32,1 % (96 patients sur 299)
- **Préparation :** aucune transformation ; `prepare_data.py` vérifie la présence de la cible, l'absence de valeurs manquantes et que la cible vaut 0 ou 1

## Bonus 2 : application Streamlit

L'application charge `heart-failure-model@champion` depuis le Model Registry, affiche sa version et ses métriques, puis compare ses prédictions à la réalité sur des patients du jeu de test.

Prérequis : le fichier `.env` est rempli et le DAG a tourné au moins une fois (champion enregistré et `data/heart_clean.csv` créé).

Application : http://localhost:8501. Un nouveau champion est pris en compte au rechargement de la page.

```
app/
├── streamlit_app.py   # interface
├── registry.py        # accès au Model Registry MLflow
├── patients.py        # jeu de test et prédictions
├── config.py          # noms et réglages
├── requirements.txt   # versions identiques à l'entraînement
└── Dockerfile         # image séparée de celle d'Airflow
```