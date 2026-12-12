"""Configuration package for Cinflix backend."""

from config.config import (
    BASE_DIR,
    DEFAULT_CSV_PATH,
    DEFAULT_DB_PATH,
    INSTANCE_DIR,
    Config,
)

__all__ = [
    "Config",
    "BASE_DIR",
    "INSTANCE_DIR",
    "DEFAULT_DB_PATH",
    "DEFAULT_CSV_PATH",
]
