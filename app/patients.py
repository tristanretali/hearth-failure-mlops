import pandas as pd
from sklearn.model_selection import train_test_split

from config import RANDOM_STATE, TARGET

LABELS = {0: "Survie", 1: "Décès"}


def load_test_set(path, test_size):
    """Retrouve les patients du jeu de test : même découpage que train.py."""
    df = pd.read_csv(path, index_col=0)
    X = df.drop(columns=[TARGET]).astype("float64")   # types exigés par la signature
    y = df[TARGET]
    _, X_test, _, y_test = train_test_split(X, y, test_size=test_size,
                                            random_state=RANDOM_STATE, stratify=y)
    return X_test, y_test


def predict_patients(model, X, y):
    """Tableau à afficher : prédiction, réalité, puis les variables de chaque patient."""
    predictions = pd.Series(model.predict(X), index=X.index).astype(int)
    results = pd.DataFrame({
        "Patient": X.index,
        "Prédiction": predictions.map(LABELS),
        "Réalité": y.map(LABELS),
        "Correct": predictions == y,
    })
    return pd.concat([results, X], axis=1)
