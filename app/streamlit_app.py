import streamlit as st

from config import ALIAS, DATA_PATH, DEFAULT_TEST_SIZE, MODEL_NAME
from patients import load_test_set, predict_patients
from registry import get_champion, load_model


@st.cache_resource(show_spinner="Téléchargement du modèle depuis MLflow...")
def cached_model(version):
    # Le cache est indexé par version : un nouveau champion est téléchargé automatiquement
    return load_model(version)


def show_champion(champion):
    st.subheader("Modèle en service")
    version, recall, precision, auc = st.columns(4)
    version.metric("Version", champion.version)
    recall.metric("Recall", f"{champion.metrics['recall']:.3f}")
    precision.metric("Precision", f"{champion.metrics['precision']:.3f}")
    auc.metric("AUC", f"{champion.metrics['auc']:.3f}")

    params = champion.params
    settings = [
        f"algorithme : {params.get('model')}",
        f"class_weight : {params.get('class_weight')}",
        f"test_size : {params.get('test_size')}",
    ]
    if params.get("model") == "rf":
        settings += [
            f"n_estimators : {params.get('n_estimators')}",
            f"max_depth : {params.get('max_depth')}",
        ]
    st.caption(f"Run « {champion.run_name} » — " + " · ".join(settings))


def show_predictions(model, test_size):
    st.subheader("Prédictions sur des patients du jeu de test")
    X_test, y_test = load_test_set(DATA_PATH, test_size)

    count = st.slider(
        "Nombre de patients", min_value=1, max_value=len(X_test), value=10
    )
    results = predict_patients(model, X_test.head(count), y_test.head(count))

    st.write(f"**{int(results['Correct'].sum())} bonnes prédictions sur {count}**")
    st.dataframe(results, hide_index=True)
    st.caption(
        f"{len(X_test)} patients dans le jeu de test de `{DATA_PATH}`, "
        "découpé comme à l'entraînement du champion."
    )


def main():
    st.set_page_config(page_title="Heart Failure - Champion", layout="wide")
    st.title("Heart Failure : prédiction avec le modèle champion")
    st.caption(f"Modèle `{MODEL_NAME}@{ALIAS}` chargé depuis le Model Registry MLflow.")

    try:
        champion = get_champion()
        model = cached_model(champion.version)
    except (
        Exception
    ) as error:  # pas de champion, identifiants refusés, serveur injoignable
        st.error(f"Impossible de charger le champion : {error}")
        st.info(
            "Vérifiez le fichier .env et qu'un champion existe (lancez le DAG une fois)."
        )
        st.stop()

    show_champion(champion)

    try:
        show_predictions(
            model, float(champion.params.get("test_size", DEFAULT_TEST_SIZE))
        )
    except FileNotFoundError:
        st.error(
            f"Fichier `{DATA_PATH}` introuvable : lancez le DAG pour préparer les données."
        )


main()
