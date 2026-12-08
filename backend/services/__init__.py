"""Backend services package (database seeding/serialization and ML recommender)."""

from services.db_service import (
    fetch_movies_by_ids,
    init_db,
    seed_default_users,
    seed_movies_from_csv,
    serialize_movies,
    serialize_user_state,
)
from services.recommender import MovieRecommender

__all__ = [
    "init_db",
    "seed_movies_from_csv",
    "seed_default_users",
    "serialize_movies",
    "serialize_user_state",
    "fetch_movies_by_ids",
    "MovieRecommender",
]
