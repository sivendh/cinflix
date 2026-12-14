"""Movie catalog, genres, and admin CRUD routes."""

import math

from flask import request
from flask_jwt_extended import jwt_required
from flask_restful import Resource
from sqlalchemy import func, or_

from auth import (
    get_optional_user_id,
    get_recommender,
    get_required_user_id,
    role_required,
)
from models import Movie, UserMovie, db, parse_genres
from services import fetch_movies_by_ids, serialize_movies

SORT_ORDERS = {
    "popularity": (Movie.popularity.desc(), Movie.id.asc()),
    "vote_average": (
        Movie.vote_average.desc(),
        Movie.vote_count.desc(),
        Movie.id.asc(),
    ),
    "release_date": (Movie.release_date.desc(), Movie.id.asc()),
    "title": (func.lower(Movie.title).asc(), Movie.id.asc()),
}


def _apply_genre_filter(query, genre: str):
    """Filter a Movie query by normalized comma-delimited genre."""
    normalized_col = func.lower("," + func.replace(Movie.genre, ", ", ",") + ",")
    return query.filter(normalized_col.like(f"%,{genre.lower()},%"))


class GenreListResource(Resource):
    """Return sorted unique genres across all movies."""

    def get(self):
        unique_genres: set[str] = set()
        for movie in Movie.query.with_entities(Movie.genre).all():
            for genre in parse_genres(movie.genre):
                unique_genres.add(genre)
        return {"genres": sorted(unique_genres)}, 200


class LanguageListResource(Resource):
    """Return sorted distinct non-empty original_language values."""

    def get(self):
        rows = (
            Movie.query.with_entities(Movie.original_language)
            .filter(Movie.original_language.isnot(None), Movie.original_language != "")
            .distinct()
            .all()
        )
        languages = sorted({r[0].strip() for r in rows if r[0] and r[0].strip()})
        return {"languages": languages}, 200


class MovieSurpriseResource(Resource):
    """Return a random movie, optionally filtered by genre."""

    @jwt_required(optional=True)
    def get(self):
        user_id = get_optional_user_id()
        genre = (request.args.get("genre") or "").strip()

        query = Movie.query
        if genre:
            query = _apply_genre_filter(query, genre)

        movie_row = query.order_by(func.random()).first()
        if movie_row is None:
            return {"message": "No matching movie found"}, 404

        return {"movie": serialize_movies([movie_row], user_id=user_id)[0]}, 200


class MovieListResource(Resource):
    """List/search/filter movies or create a new movie (admin only)."""

    @jwt_required(optional=True)
    def get(self):
        user_id = get_optional_user_id()
        q = (request.args.get("q") or request.args.get("search") or "").strip()
        genre = (request.args.get("genre") or "").strip()
        sort_key = (request.args.get("sort") or "popularity").strip()
        order_by = SORT_ORDERS.get(sort_key, SORT_ORDERS["popularity"])

        try:
            page = max(1, int(request.args.get("page", 1)))
        except ValueError:
            page = 1
        try:
            per_page = min(100, max(1, int(request.args.get("per_page", 24))))
        except ValueError:
            per_page = 24

        query = Movie.query

        if q:
            like_q = f"%{q}%"
            query = query.filter(
                or_(Movie.title.ilike(like_q), Movie.overview.ilike(like_q))
            )

        if genre:
            query = _apply_genre_filter(query, genre)

        language = (request.args.get("language") or "").strip()
        if language:
            query = query.filter(Movie.original_language == language)

        year_from_raw = (request.args.get("year_from") or "").strip()
        if year_from_raw:
            try:
                year_from = int(year_from_raw)
            except ValueError:
                year_from = None
            if year_from is not None:
                query = query.filter(
                    func.length(Movie.release_date) >= 4,
                    func.substr(Movie.release_date, 1, 4) >= f"{year_from:04d}",
                )

        year_to_raw = (request.args.get("year_to") or "").strip()
        if year_to_raw:
            try:
                year_to = int(year_to_raw)
            except ValueError:
                year_to = None
            if year_to is not None:
                query = query.filter(
                    func.length(Movie.release_date) >= 4,
                    func.substr(Movie.release_date, 1, 4) <= f"{year_to:04d}",
                )

        min_rating_raw = (request.args.get("min_rating") or "").strip()
        if min_rating_raw:
            try:
                min_rating = float(min_rating_raw)
            except ValueError:
                min_rating = None
            if min_rating is not None:
                query = query.filter(Movie.vote_average >= min_rating)

        total = query.count()
        rows = (
            query.order_by(*order_by)
            .offset((page - 1) * per_page)
            .limit(per_page)
            .all()
        )
        movies = serialize_movies(rows, user_id=user_id)

        total_pages = math.ceil(total / per_page) if total > 0 else 1
        return {
            "movies": movies,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages,
        }, 200

    @role_required("admin")
    def post(self):
        user_id = get_required_user_id()
        data = request.get_json(silent=True) or {}
        title = (data.get("title") or "").strip()
        overview = (data.get("overview") or "").strip()
        release_date = (data.get("release_date") or "").strip()
        genre = ", ".join(parse_genres(data.get("genre")))
        poster_url = (data.get("poster_url") or "").strip()
        original_language = (data.get("original_language") or "en").strip() or "en"

        if not title or not overview or not release_date or not genre or not poster_url:
            return {
                "message": "title, overview, release_date, genre, and poster_url are required"
            }, 400

        try:
            vote_average = float(data.get("vote_average", 0.0) or 0.0)
        except (TypeError, ValueError):
            return {"message": "vote_average must be a number"}, 400

        movie = Movie(
            title=title,
            overview=overview,
            release_date=release_date,
            popularity=0.0,
            vote_count=0,
            vote_average=vote_average,
            original_language=original_language,
            genre=genre,
            poster_url=poster_url,
        )
        db.session.add(movie)
        db.session.commit()

        serialized = serialize_movies([movie], user_id=user_id)[0]
        get_recommender().refresh()
        return {"movie": serialized}, 201


class MovieDetailResource(Resource):
    """Fetch movie details + similar movies, or delete a movie (admin only)."""

    @jwt_required(optional=True)
    def get(self, movie_id: int):
        user_id = get_optional_user_id()
        movie_row = Movie.query.filter_by(id=movie_id).first()
        if movie_row is None:
            return {"message": "Movie not found"}, 404

        movie = serialize_movies([movie_row], user_id=user_id)[0]
        similar_pairs = get_recommender().get_similar_movies(movie_id, limit=8)
        similar_ids = [mid for mid, _ in similar_pairs]
        score_map = dict(similar_pairs)
        similar = fetch_movies_by_ids(
            similar_ids, user_id=user_id, similarity_scores=score_map
        )
        next_ids = get_recommender().get_next_in_series(movie_id, limit=5)
        next_in_series = fetch_movies_by_ids(next_ids, user_id=user_id)

        review_rows = (
            UserMovie.query.filter(
                UserMovie.movie_id == movie_id,
                UserMovie.review.isnot(None),
                func.trim(UserMovie.review) != "",
            )
            .order_by(UserMovie.updated_at.desc(), UserMovie.id.desc())
            .all()
        )
        reviews = [
            {
                "id": um.id,
                "user_id": um.user_id,
                "username": um.user.username,
                "rating": um.rating,
                "review": um.review,
                "updated_at": um.updated_at.isoformat() if um.updated_at else None,
            }
            for um in review_rows
        ]
        return {
            "movie": movie,
            "similar": similar,
            "next_in_series": next_in_series,
            "reviews": reviews,
        }, 200

    @role_required("admin")
    def put(self, movie_id: int):
        user_id = get_required_user_id()
        movie_row = Movie.query.filter_by(id=movie_id).first()
        if movie_row is None:
            return {"message": "Movie not found"}, 404

        data = request.get_json(silent=True) or {}

        if "title" in data:
            title = (data.get("title") or "").strip()
            if not title:
                return {"message": "title cannot be empty"}, 400
            movie_row.title = title

        if "overview" in data:
            movie_row.overview = (data.get("overview") or "").strip()

        if "release_date" in data:
            movie_row.release_date = (data.get("release_date") or "").strip()

        if "genre" in data:
            genre = ", ".join(parse_genres(data.get("genre")))
            if not genre:
                return {"message": "genre cannot be empty"}, 400
            movie_row.genre = genre

        if "poster_url" in data:
            poster_url = (data.get("poster_url") or "").strip()
            if not poster_url:
                return {"message": "poster_url cannot be empty"}, 400
            movie_row.poster_url = poster_url

        if "original_language" in data:
            movie_row.original_language = (
                data.get("original_language") or ""
            ).strip() or "en"

        if "vote_average" in data:
            try:
                movie_row.vote_average = float(data["vote_average"])
            except (TypeError, ValueError):
                return {"message": "vote_average must be a number"}, 400

        db.session.commit()
        get_recommender().refresh()
        return {"movie": serialize_movies([movie_row], user_id=user_id)[0]}, 200

    @role_required("admin")
    def delete(self, movie_id: int):
        movie_row = Movie.query.filter_by(id=movie_id).first()
        if movie_row is None:
            return {"message": "Movie not found"}, 404

        db.session.delete(movie_row)
        db.session.commit()

        get_recommender().refresh()
        return {"message": "Movie deleted"}, 200
