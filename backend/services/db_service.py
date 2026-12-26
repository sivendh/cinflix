"""ORM database initialization, CSV/user seeding, and movie serializers."""

import os
from typing import Any, Optional

import pandas as pd
from flask import Flask
from sqlalchemy import func, or_, text

from config.config import DEFAULT_CSV_PATH
from models import Movie, User, UserMovie, db, parse_genres


def seed_movies_from_csv(csv_path: str) -> int:
    """Load movies from CSV into the movies table if it is currently empty."""
    if Movie.query.count() > 0:
        return 0
    if not os.path.exists(csv_path):
        return 0

    df = pd.read_csv(csv_path, encoding="utf-8-sig")
    df.columns = df.columns.astype(str).str.strip()
    df = df.dropna(subset=["Title", "Genre", "Poster_Url"]).copy()

    for col in ("Title", "Genre", "Poster_Url"):
        df[col] = df[col].astype(str).str.strip()
    df = df[(df["Title"] != "") & (df["Genre"] != "") & (df["Poster_Url"] != "")]

    df["Overview"] = df["Overview"].fillna("").astype(str).str.strip()
    df["Release_Date"] = df["Release_Date"].fillna("").astype(str).str.strip()
    df["Original_Language"] = (
        df["Original_Language"].fillna("en").astype(str).str.strip().replace("", "en")
    )

    df["Popularity"] = pd.to_numeric(df["Popularity"], errors="coerce").fillna(0.0)
    df["Vote_Count"] = (
        pd.to_numeric(df["Vote_Count"], errors="coerce").fillna(0).astype(int)
    )
    df["Vote_Average"] = pd.to_numeric(df["Vote_Average"], errors="coerce").fillna(0.0)

    mappings = [
        {
            "title": title,
            "overview": overview,
            "release_date": release_date,
            "popularity": float(popularity),
            "vote_count": int(vote_count),
            "vote_average": float(vote_average),
            "original_language": original_language,
            "genre": genre,
            "poster_url": poster_url,
        }
        for title, overview, release_date, popularity, vote_count, vote_average, original_language, genre, poster_url in zip(
            df["Title"],
            df["Overview"],
            df["Release_Date"],
            df["Popularity"],
            df["Vote_Count"],
            df["Vote_Average"],
            df["Original_Language"],
            df["Genre"],
            df["Poster_Url"],
        )
    ]

    db.session.bulk_insert_mappings(Movie, mappings)
    db.session.commit()
    return len(mappings)


def seed_default_users() -> None:
    """Seed the default admin and demo user accounts if not already present."""
    defaults = [
        ("admin", "admin@cinflix.com", "admin123", "admin", ""),
        (
            "demo",
            "user@cinflix.com",
            "user123",
            "user",
            "Action, Science Fiction",
        ),
    ]
    created = False
    for username, email, password, role, preferred_genres in defaults:
        existing = User.query.filter(
            or_(User.username == username, User.email == email)
        ).first()
        if existing is None:
            user = User(
                username=username,
                email=email,
                role=role,
                preferred_genres=preferred_genres,
            )
            user.set_password(password)
            db.session.add(user)
            created = True
    if created:
        db.session.commit()


def _ensure_user_movies_columns() -> None:
    """Add new columns to user_movies on existing SQLite databases if missing."""
    if db.engine.dialect.name != "sqlite":
        return

    rows = db.session.execute(text("PRAGMA table_info(user_movies)")).fetchall()
    existing_cols = {row[1] for row in rows}
    altered = False

    if "review" not in existing_cols:
        db.session.execute(text("ALTER TABLE user_movies ADD COLUMN review TEXT"))
        altered = True
    if "not_interested" not in existing_cols:
        db.session.execute(
            text(
                "ALTER TABLE user_movies ADD COLUMN not_interested BOOLEAN NOT NULL DEFAULT 0"
            )
        )
        altered = True
    if "recommendation_feedback" not in existing_cols:
        db.session.execute(
            text("ALTER TABLE user_movies ADD COLUMN recommendation_feedback INTEGER")
        )
        altered = True
    if "view_count" not in existing_cols:
        db.session.execute(
            text("ALTER TABLE user_movies ADD COLUMN view_count INTEGER NOT NULL DEFAULT 0")
        )
        altered = True
    if "last_viewed_at" not in existing_cols:
        db.session.execute(
            text("ALTER TABLE user_movies ADD COLUMN last_viewed_at DATETIME")
        )
        altered = True

    room_rows = db.session.execute(text("PRAGMA table_info(watch_rooms)")).fetchall()
    if room_rows:
        room_cols = {row[1] for row in room_rows}
        if "preferred_genres" not in room_cols:
            db.session.execute(
                text(
                    "ALTER TABLE watch_rooms ADD COLUMN preferred_genres TEXT NOT NULL DEFAULT ''"
                )
            )
            altered = True

    list_rows = db.session.execute(text("PRAGMA table_info(custom_lists)")).fetchall()
    if list_rows:
        list_cols = {row[1] for row in list_rows}
        if "is_public" not in list_cols:
            db.session.execute(
                text(
                    "ALTER TABLE custom_lists ADD COLUMN is_public BOOLEAN NOT NULL DEFAULT 0"
                )
            )
            altered = True

    if altered:
        db.session.commit()


def _ensure_recommendation_event_columns() -> None:
    """Migrate the original search-query column to its non-reserved ORM name."""
    if db.engine.dialect.name != "sqlite":
        return

    rows = db.session.execute(
        text("PRAGMA table_info(recommendation_events)")
    ).fetchall()
    existing_cols = {row[1] for row in rows}
    if not rows or "query_text" in existing_cols or "query" not in existing_cols:
        return

    db.session.execute(
        text("ALTER TABLE recommendation_events ADD COLUMN query_text VARCHAR(160)")
    )
    db.session.execute(
        text(
            "UPDATE recommendation_events SET query_text = query "
            "WHERE query_text IS NULL"
        )
    )
    db.session.commit()


def init_db(app: Flask, csv_path: Optional[str] = None) -> None:
    """Create tables via SQLAlchemy ORM and seed movies/users."""
    resolved_csv = csv_path or DEFAULT_CSV_PATH
    db_path = app.config.get("DATABASE")
    if db_path:
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
    with app.app_context():
        db.create_all()
        _ensure_user_movies_columns()
        _ensure_recommendation_event_columns()
        seed_movies_from_csv(resolved_csv)
        seed_default_users()


def serialize_user_state(user_movie: Optional[UserMovie]) -> dict[str, Any]:
    """Serialize a UserMovie ORM row (or None) into the API user_state dict."""
    if user_movie is None:
        return {
            "in_watchlist": False,
            "watched": False,
            "rating": None,
            "review": None,
            "not_interested": False,
        }
    return {
        "in_watchlist": bool(user_movie.in_watchlist),
        "watched": bool(user_movie.watched),
        "rating": user_movie.rating,
        "review": user_movie.review,
        "not_interested": bool(user_movie.not_interested),
    }


def serialize_movies(
    movies: list[Movie],
    user_id: Optional[int] = None,
    similarity_scores: Optional[dict[int, float]] = None,
    match_reasons: Optional[dict[int, str]] = None,
) -> list[dict[str, Any]]:
    """Serialize Movie ORM instances with aggregated user ratings and per-user state."""
    if not movies:
        return []

    movie_ids = [m.id for m in movies]

    rating_rows = (
        db.session.query(
            UserMovie.movie_id,
            func.avg(UserMovie.rating).label("avg_rating"),
            func.count(UserMovie.rating).label("rating_count"),
        )
        .filter(UserMovie.movie_id.in_(movie_ids), UserMovie.rating.isnot(None))
        .group_by(UserMovie.movie_id)
        .all()
    )
    ratings_map = {
        r.movie_id: (
            round(float(r.avg_rating), 2) if r.avg_rating is not None else None,
            int(r.rating_count),
        )
        for r in rating_rows
    }

    user_state_map: dict[int, dict[str, Any]] = {}
    if user_id is not None:
        state_rows = UserMovie.query.filter(
            UserMovie.user_id == user_id, UserMovie.movie_id.in_(movie_ids)
        ).all()
        for r in state_rows:
            user_state_map[r.movie_id] = serialize_user_state(r)

    default_user_state = serialize_user_state(None)
    results: list[dict[str, Any]] = []
    for m in movies:
        avg_rating, rating_count = ratings_map.get(m.id, (None, 0))
        user_state = user_state_map.get(m.id, default_user_state)
        item: dict[str, Any] = {
            "id": m.id,
            "title": m.title,
            "overview": m.overview,
            "release_date": m.release_date,
            "popularity": m.popularity,
            "vote_count": m.vote_count,
            "vote_average": m.vote_average,
            "original_language": m.original_language,
            "genre": m.genre,
            "genres": parse_genres(m.genre),
            "poster_url": m.poster_url,
            "user_rating_avg": avg_rating,
            "user_rating_count": rating_count,
            "user_state": user_state,
        }
        if similarity_scores is not None and m.id in similarity_scores:
            item["similarity_score"] = round(float(similarity_scores[m.id]), 4)
        if match_reasons is not None and m.id in match_reasons:
            item["match_reason"] = match_reasons[m.id]
        results.append(item)
    return results


def fetch_movies_by_ids(
    movie_ids: list[int],
    user_id: Optional[int] = None,
    similarity_scores: Optional[dict[int, float]] = None,
    match_reasons: Optional[dict[int, str]] = None,
) -> list[dict[str, Any]]:
    """Fetch movies by ID list via ORM while preserving the caller's ordering."""
    if not movie_ids:
        return []
    rows = Movie.query.filter(Movie.id.in_(movie_ids)).all()
    row_map = {m.id: m for m in rows}
    ordered = [row_map[mid] for mid in movie_ids if mid in row_map]
    return serialize_movies(
        ordered,
        user_id=user_id,
        similarity_scores=similarity_scores,
        match_reasons=match_reasons,
    )
