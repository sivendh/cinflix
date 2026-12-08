"""Application configuration for Cinflix backend."""

import os
from datetime import timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "cinflix.db")
DEFAULT_CSV_PATH = os.path.join(BASE_DIR, "dataset", "movie_dataset.csv")


class Config:
    """Default Flask, SQLAlchemy, and JWT configuration."""

    DATABASE = DEFAULT_DB_PATH
    CSV_PATH = DEFAULT_CSV_PATH
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get(
        "JWT_SECRET_KEY", "cinflix-dev-secret-key-change-in-production"
    )
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=1)
    PROPAGATE_EXCEPTIONS = True
