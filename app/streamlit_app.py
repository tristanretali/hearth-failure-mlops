import streamlit as st

from config import DATA_PATH, DEFAULT_TEST_SIZE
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

    show_settings(champion)


def describe_settings(params):
    """Traduit les paramètres du run en étiquettes lisibles : (texte, icône)."""
    is_forest = params.get("model") == "rf"
    balanced = params.get("class_weight") == "balanced"
    test_size = float(params.get("test_size", DEFAULT_TEST_SIZE))
    settings = [
        ("Forêt aléatoire" if is_forest else "Régression logistique",
         ":material/park:" if is_forest else ":material/show_chart:"),
        ("Classes équilibrées" if balanced else "Classes non pondérées",
         ":material/balance:"),
        (f"Test : {test_size:.0%} des patients", ":material/science:"),
    ]
    if is_forest:
        depth = params.get("max_depth")
        settings += [
            (f"{params.get('n_estimators')} arbres", ":material/forest:"),
            (f"Profondeur max : {'illimitée' if depth in (None, 'None') else depth}",
             ":material/height:"),
        ]
    return settings


def show_settings(champion):
    with st.container(border=True):
        st.markdown(f"**Run d'entraînement** `{champion.run_name}`")
        with st.container(horizontal=True):
            for label, icon in describe_settings(champion.params):
                st.badge(label, icon=icon, color="blue")


def show_predictions(model, test_size):
    st.subheader("Prédictions sur des patients du jeu de test")
    X_test, y_test = load_test_set(DATA_PATH, test_size)

    count = st.slider(
        "Nombre de patients", min_value=1, max_value=len(X_test), value=10
    )
    results = predict_patients(model, X_test.head(count), y_test.head(count))

    st.write(f"**{int(results['Correct'].sum())} bonnes prédictions sur {count}**")
    st.dataframe(results, hide_index=True)


def main():
    st.set_page_config(page_title="Heart Failure - Champion", layout="wide")
    st.title("Heart Failure : prédiction avec le modèle champion")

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
