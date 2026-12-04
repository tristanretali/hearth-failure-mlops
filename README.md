# Groupe X – Heart Failure Clinical Records

***Membres et roles : ** Tristan RETALI (Données + Bonus 2 (Streamlit)), Sirine KHLIFI (Modèle et Mlflow et Qualite et rendu ), Abdoul DIAW (Modèle et Mlflow et Qualite et rendu ), Carlos RODRIGUES DIAS (Orchestration + Bonus 3 (paramètre model)), HAJJI Chaimae (Orchestration + Bonus 3 (paramètre model))  ****
**Lien de la vidéo :** ...
**Lien du code (GitHub) :** https://github.com/tristanretali/hearth-failure-mlops
**Lien de l'interface MLflow (DagsHub) :** https://dagshub.com/tristanretali/heart-failure-mlops.mlflow

## Données
- **Jeu :** Heart Failure Clinical Records (UCI), 299 patients, 12 variables
- **Cible :** `DEATH_EVENT` (1 = décès pendant le suivi)
- **Cas positifs :** 32,1 % (96 patients sur 299)
- **Préparation :** aucune transformation. `prepare_data.py` vérifie la présence de la cible, l'absence de valeurs manquantes et que la cible vaut 0 ou 1.

## Métrique
Nous retenons le **recall** (part des décès réellement détectés). Rater un patient qui va décéder (faux négatif) est bien plus grave qu'une fausse alerte (faux positif), qui entraîne seulement un suivi supplémentaire. L'accuracy est trompeuse ici : `rf-none` a la meilleure accuracy (0,833) mais ne détecte qu'un décès sur deux.

## Résultats
| Run | Réglages | Accuracy | Precision | Recall | F1 | AUC |
|---|---|---|---|---|---|---|
| rf-none | rf, class_weight=none, max_depth=2, n_estimators=200 | 0,833 | 0,938 | 0,517 | 0,667 | 0,895 |
| rf-balanced | rf, class_weight=balanced, max_depth=8, n_estimators=200 | 0,811 | 0,714 | **0,690** | 0,702 | 0,897 |

Autres runs : logreg-none (recall 0,655) et logreg-balanced (recall 0,655).

**Réglage retenu :** `rf` + `class_weight=balanced` + `max_depth=8`, meilleur recall (0,690 contre 0,517). Ce modèle est la **version 2** de `heart-failure-model`, avec l'alias **champion**. Le gain vient à la fois de `balanced` (les décès pèsent plus lourd à l'entraînement) et d'arbres plus profonds.

**Champion / challenger :**
- 1ᵉʳ lancement : aucun champion, le modèle devient la version 1.
- Lancements suivants : `register_if_better` réévalue le champion sur le même jeu de test (même découpage, `random_state=42`) et ne crée une nouvelle version que si le challenger a un recall **strictement** supérieur. Un modèle équivalent ou moins bon ne remplace donc pas le champion.

## Bonus réalisés
- **Bonus 3, choix du modèle au lancement :** le formulaire Déclencher propose des listes déroulantes (`model` : logreg/rf, `class_weight` : none/balanced) et d'autres réglages (`test_size`, `n_estimators`, `max_depth`), sans modifier le code. Lancement avec `rf-none` : recall 0,517 contre 0,655 pour le champion, qui reste donc en service (capture 09).


- **Bonus 2 : application Streamlit :**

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

## Difficultés rencontrées et solutions
- **Port 8080 déjà utilisé :** l'Airflow du TP 3 tournait encore. Nous l'avons arrêté avant de relancer le projet.
- **Premier lancement du DAG en échec :** `raw_file` pointait encore vers le fichier du TP 3 (crédit bancaire). Nous avons adapté le DAG (renommé `heart_failure_pipeline`, bon fichier par défaut, `check_drift` retiré).
- **Nouveau DAG invisible dans Airflow :** Airflow ne cherche de nouveaux fichiers que toutes les 5 minutes (`refresh_interval = 300`). Nous avons redémarré `airflow-dag-processor`.
- **Lignes `ERROR` dans les logs de `register_if_better` :** ce sont des messages d'information de MLflow écrits sur la sortie d'erreur, pas de vraies erreurs (la tâche est en Succès).