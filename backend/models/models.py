"""SQLAlchemy ORM models for Cinflix."""

from datetime import datetime, timezone
from typing import Any

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def parse_genres(genre_value: Any) -> list[str]:
    """Normalize a comma-separated string or iterable of genres into a clean list."""
    if not genre_value:
        return []
    if isinstance(genre_value, str):
        parts = [g.strip() for g in genre_value.split(",")]
    else:
        try:
            parts = [str(g).strip() for g in genre_value]
        except TypeError:
            return []
    seen: set[str] = set()
    result: list[str] = []
    for part in parts:
        if part and part not in seen:
            seen.add(part)
            result.append(part)
    return result


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(120), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(32), default="user", nullable=False)
    preferred_genres = db.Column(db.Text, default="", nullable=False)
    created_at = db.Column(db.DateTime, default=_utcnow, nullable=False)

    # Relationships
    user_movies = db.relationship(
        "UserMovie", backref="user", lazy=True, cascade="all, delete-orphan"
    )
    custom_lists = db.relationship(
        "CustomList", backref="user", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "preferred_genres": parse_genres(self.preferred_genres),
        }

    def __repr__(self) -> str:
        return f"<User {self.email}>"


class Movie(db.Model):
    __tablename__ = "movies"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    overview = db.Column(db.Text, default="", nullable=False)
    release_date = db.Column(db.String(32), default="", nullable=False)
    popularity = db.Column(db.Float, default=0.0, nullable=False)
    vote_count = db.Column(db.Integer, default=0, nullable=False)
    vote_average = db.Column(db.Float, default=0.0, nullable=False)
    original_language = db.Column(db.String(16), default="en", nullable=False)
    genre = db.Column(db.Text, nullable=False)
    poster_url = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=_utcnow, nullable=False)

    # Relationships
    user_movies = db.relationship(
        "UserMovie", backref="movie", lazy=True, cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Movie {self.title}>"


class UserMovie(db.Model):
    __tablename__ = "user_movies"
    __table_args__ = (
        db.UniqueConstraint("user_id", "movie_id", name="uq_user_movie"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    movie_id = db.Column(db.Integer, db.ForeignKey("movies.id"), nullable=False)
    in_watchlist = db.Column(db.Boolean, default=False, nullable=False)
    watched = db.Column(db.Boolean, default=False, nullable=False)
    rating = db.Column(db.Integer, nullable=True)
    review = db.Column(db.Text, nullable=True)
    not_interested = db.Column(db.Boolean, default=False, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=_utcnow, onupdate=_utcnow, nullable=False
    )

    def __repr__(self) -> str:
        return f"<UserMovie user_id={self.user_id} movie_id={self.movie_id}>"


class CustomList(db.Model):
    __tablename__ = "custom_lists"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, default="", nullable=False)
    created_at = db.Column(db.DateTime, default=_utcnow, nullable=False)

    items = db.relationship(
        "CustomListItem",
        backref="custom_list",
        lazy=True,
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<CustomList id={self.id} name={self.name}>"


class CustomListItem(db.Model):
    __tablename__ = "custom_list_items"
    __table_args__ = (
        db.UniqueConstraint("list_id", "movie_id", name="uq_custom_list_movie"),
    )

    id = db.Column(db.Integer, primary_key=True)
    list_id = db.Column(db.Integer, db.ForeignKey("custom_lists.id"), nullable=False)
    movie_id = db.Column(db.Integer, db.ForeignKey("movies.id"), nullable=False)
    added_at = db.Column(db.DateTime, default=_utcnow, nullable=False)

    movie = db.relationship("Movie", lazy=True)

    def __repr__(self) -> str:
        return f"<CustomListItem list_id={self.list_id} movie_id={self.movie_id}>"
