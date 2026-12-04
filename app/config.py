import os

TARGET = "DEATH_EVENT"
MODEL_NAME = "heart-failure-model"
ALIAS = "champion"

DATA_PATH = os.getenv("DATA_PATH", "data/heart_clean.csv")

RANDOM_STATE = 42
DEFAULT_TEST_SIZE = 0.3
