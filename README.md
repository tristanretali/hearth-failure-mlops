# projet-final-mlops

## Données

Jeu **Heart Failure Clinical Records** (UCI) :

- **Lignes :** 299 patients, 12 variables
- **Cible :** `DEATH_EVENT` (1 = décès pendant le suivi)
- **Cas positifs :** 32,1 % (96 patients sur 299)
- **Préparation :** aucune transformation ; `prepare_data.py` vérifie la présence de la cible, l'absence de valeurs manquantes et que la cible vaut 0 ou 1