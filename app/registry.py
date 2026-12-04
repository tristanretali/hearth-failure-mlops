from dataclasses import dataclass

import mlflow
from mlflow import MlflowClient

from config import ALIAS, MODEL_NAME


@dataclass(frozen=True)
class Champion:
    """Version du modèle qui porte l'alias « champion », avec les infos de son run."""
    version: str
    run_name: str
    params: dict
    metrics: dict


def get_champion():
    """Interroge le Registry : quelle version porte l'alias aujourd'hui ?"""
    client = MlflowClient()
    version = client.get_model_version_by_alias(MODEL_NAME, ALIAS)
    run = client.get_run(version.run_id)
    return Champion(version=str(version.version),
                    run_name=run.info.run_name,
                    params=run.data.params,
                    metrics=run.data.metrics)


def load_model(version):
    """Charge une version précise, pour que la version affichée soit celle qui prédit."""
    # pyfunc = format générique : même code pour la régression logistique et la forêt
    return mlflow.pyfunc.load_model(f"models:/{MODEL_NAME}/{version}")
