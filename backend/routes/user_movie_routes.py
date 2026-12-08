"""User watchlist, watched history, ratings, and ML recommendation routes."""

from collections import Counter

from flask import request
from flask_jwt_extended import jwt_required
from flask_restful import Resource

from auth import get_recommender, get_required_user_id, get_user_or_404
from models import Movie, UserMovie, db, parse_genres
from services import fetch_movies_by_ids, serialize_movies, serialize_user_state


def _get_user_flagged_movies(flag_attr: str) -> tuple[dict, int]:
    """Fetch movies for the current user where the given boolean flag is True."""
    user_id = get_required_user_id()
    flag_col = getattr(UserMovie, flag_attr)
    rows = (
        Movie.query.join(UserMovie, UserMovie.movie_id == Movie.id)
        .filter(UserMovie.user_id == user_id, flag_col.is_(True))
        .order_by(UserMovie.updated_at.desc(), Movie.id.desc())
        .all()
    )
    return {"movies": serialize_movies(rows, user_id=user_id)}, 200


class WatchlistResource(Resource):
    """Return all movies in the authenticated user's watchlist."""

    @jwt_required()
    def get(self):
        return _get_user_flagged_movies("in_watchlist")


class WatchedResource(Resource):
    """Return all movies marked as watched by the authenticated user."""

    @jwt_required()
    def get(self):
        return _get_user_flagged_movies("watched")


class UserMovieStateResource(Resource):
    """Upsert watchlist, watched status, and rating for a movie."""

    @jwt_required()
    def post(self, movie_id: int):
        user_id = get_required_user_id()
        data = request.get_json(silent=True) or {}

        if Movie.query.filter_by(id=movie_id).first() is None:
            return {"message": "Movie not found"}, 404

        user_movie = UserMovie.query.filter_by(
            user_id=user_id, movie_id=movie_id
        ).first()
        if user_movie is None:
            user_movie = UserMovie(
                user_id=user_id,
                movie_id=movie_id,
                in_watchlist=False,
                watched=False,
                rating=None,
            )
            db.session.add(user_movie)

        if "in_watchlist" in data:
            user_movie.in_watchlist = bool(data["in_watchlist"])
        if "watched" in data:
            user_movie.watched = bool(data["watched"])
        if "not_interested" in data:
            user_movie.not_interested = bool(data["not_interested"])

        if "review" in data:
            raw_review = data["review"]
            if raw_review is None:
                user_movie.review = None
            else:
                cleaned_review = str(raw_review).strip()
                user_movie.review = cleaned_review if cleaned_review else None

        if "rating" in data:
            raw_rating = data["rating"]
            if raw_rating is None:
                user_movie.rating = None
            else:
                try:
                    rating = int(raw_rating)
                except (TypeError, ValueError):
                    return {"message": "rating must be an integer 1-10 or null"}, 400
                if rating < 1 or rating > 10:
                    return {"message": "rating must be between 1 and 10"}, 400
                user_movie.rating = rating

        db.session.commit()

        return {
            "movie_id": movie_id,
            "user_state": serialize_user_state(user_movie),
        }, 200


class UserStatsResource(Resource):
    """Return viewing, rating, review, and top-genre statistics for the current user."""

    @jwt_required()
    def get(self):
        user_id = get_required_user_id()
        user, err = get_user_or_404(user_id)
        if err is not None:
            return err

        rows = (
            db.session.query(UserMovie, Movie.genre)
            .join(Movie, Movie.id == UserMovie.movie_id)
            .filter(UserMovie.user_id == user_id)
            .all()
        )

        watched_count = 0
        watchlist_count = 0
        ratings: list[int] = []
        review_count = 0
        genre_counter: Counter[str] = Counter()

        for um, genre_str in rows:
            if um.watched:
                watched_count += 1
                for g in parse_genres(genre_str):
                    genre_counter[g] += 1
            if um.in_watchlist:
                watchlist_count += 1
            if um.rating is not None:
                ratings.append(int(um.rating))
            if um.review is not None and um.review.strip():
                review_count += 1

        avg_rating = round(sum(ratings) / len(ratings), 2) if ratings else None
        top_genres = [
            {"genre": genre, "count": count}
            for genre, count in sorted(
                genre_counter.items(), key=lambda item: (-item[1], item[0])
            )[:5]
        ]

        return {
            "stats": {
                "watched_count": watched_count,
                "watchlist_count": watchlist_count,
                "rated_count": len(ratings),
                "review_count": review_count,
                "avg_rating": avg_rating,
                "top_genres": top_genres,
            },
            "user": user.to_dict(),
        }, 200


class RecommendationsResource(Resource):
    """Return personalized ML movie recommendations for the current user."""

    @jwt_required()
    def get(self):
        user_id = get_required_user_id()
        try:
            limit = min(50, max(1, int(request.args.get("limit", 20))))
        except ValueError:
            limit = 20
        genres_param = (request.args.get("genres") or "").strip()

        user, err = get_user_or_404(user_id)
        if err is not None:
            return err

        preferred_genres = (
            parse_genres(genres_param)
            if genres_param
            else parse_genres(user.preferred_genres)
        )

        um_rows = UserMovie.query.filter_by(user_id=user_id).all()

        excluded_ids = [
            r.movie_id for r in um_rows if r.watched or r.not_interested
        ]
        excluded_set = set(excluded_ids)

        positive_movie_weights: dict[int, float] = {}
        negative_movie_ids: list[int] = []
        for r in um_rows:
            if r.not_interested or (r.rating is not None and r.rating <= 4):
                negative_movie_ids.append(r.movie_id)
            elif r.rating is not None and r.rating >= 8:
                positive_movie_weights[r.movie_id] = 1.5
            elif (
                (r.rating is not None and 6 <= r.rating <= 7)
                or (r.in_watchlist and (r.rating is None or r.rating >= 6))
                or (r.watched and r.rating is None)
            ):
                positive_movie_weights[r.movie_id] = 1.0

        recommender = get_recommender()
        rec_pairs = recommender.recommend_for_user(
            preferred_genres=preferred_genres,
            positive_movie_weights=positive_movie_weights,
            negative_movie_ids=negative_movie_ids,
            excluded_movie_ids=excluded_ids,
            limit=limit,
        )

        if rec_pairs:
            rec_ids = [mid for mid, _ in rec_pairs]
            score_map = dict(rec_pairs)
            movies = fetch_movies_by_ids(
                rec_ids, user_id=user_id, similarity_scores=score_map
            )
        else:
            fallback_rows = (
                Movie.query.order_by(Movie.popularity.desc())
                .limit(limit + len(excluded_set))
                .all()
            )
            filtered_rows = [
                m for m in fallback_rows if m.id not in excluded_set
            ][:limit]
            if not filtered_rows:
                filtered_rows = fallback_rows[:limit]
            score_map = {m.id: 0.0 for m in filtered_rows}
            movies = serialize_movies(
                filtered_rows,
                user_id=user_id,
                similarity_scores=score_map,
            )

        seed_candidates = [
            r
            for r in um_rows
            if not r.not_interested
            and (r.watched or (r.rating is not None and r.rating >= 6))
        ]
        seed_candidates.sort(
            key=lambda r: (
                r.rating if r.rating is not None else 5,
                r.updated_at.timestamp() if r.updated_at else 0.0,
                r.id,
            ),
            reverse=True,
        )
        top_seeds = seed_candidates[:2]

        shelves: list[dict] = []
        if top_seeds:
            seed_movie_map = {
                m.id: m
                for m in Movie.query.filter(
                    Movie.id.in_([s.movie_id for s in top_seeds])
                ).all()
            }
            for seed in top_seeds:
                seed_movie = seed_movie_map.get(seed.movie_id)
                if seed_movie is None:
                    continue
                raw_sim = recommender.get_similar_movies(
                    seed.movie_id, limit=8 + len(excluded_set)
                )
                filtered_sim = [
                    (mid, score)
                    for mid, score in raw_sim
                    if mid not in excluded_set
                ][:8]
                if not filtered_sim:
                    continue
                sim_ids = [mid for mid, _ in filtered_sim]
                sim_scores = dict(filtered_sim)
                sim_movies = fetch_movies_by_ids(
                    sim_ids, user_id=user_id, similarity_scores=sim_scores
                )
                shelves.append(
                    {
                        "title": f"Because you watched {seed_movie.title}",
                        "seed_movie_id": seed.movie_id,
                        "movies": sim_movies,
                    }
                )

        return {
            "movies": movies,
            "basis": {
                "preferred_genres": preferred_genres,
                "liked_movies_count": len(positive_movie_weights),
            },
            "shelves": shelves,
        }, 200
