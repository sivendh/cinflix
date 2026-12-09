"""Admin analytics dashboard routes."""

from collections import Counter

from flask_restful import Resource
from sqlalchemy import case, func

from auth import get_required_user_id, role_required
from models import CustomList, Movie, User, UserMovie, db, parse_genres
from services import serialize_movies


class AdminDashboardResource(Resource):
    """Return detailed platform metrics, insights, top movies, and user overview."""

    @role_required("admin")
    def get(self):
        admin_user_id = get_required_user_id()

        avg_rating_val = db.session.query(func.avg(UserMovie.rating)).filter(
            UserMovie.rating.isnot(None)
        ).scalar()

        metrics = {
            "total_movies": Movie.query.count(),
            "total_users": User.query.count(),
            "total_admins": User.query.filter_by(role="admin").count(),
            "total_watched": UserMovie.query.filter(
                UserMovie.watched.is_(True)
            ).count(),
            "total_watchlist": UserMovie.query.filter(
                UserMovie.in_watchlist.is_(True)
            ).count(),
            "total_ratings": UserMovie.query.filter(
                UserMovie.rating.isnot(None)
            ).count(),
            "total_reviews": UserMovie.query.filter(
                UserMovie.review.isnot(None), func.trim(UserMovie.review) != ""
            ).count(),
            "total_lists": CustomList.query.count(),
            "avg_platform_rating": (
                round(float(avg_rating_val), 2) if avg_rating_val is not None else None
            ),
        }

        # Top watchlisted with counts
        wl_rows = (
            db.session.query(Movie, func.count(UserMovie.id).label("wl_count"))
            .join(UserMovie, UserMovie.movie_id == Movie.id)
            .filter(UserMovie.in_watchlist.is_(True))
            .group_by(Movie.id)
            .order_by(func.count(UserMovie.id).desc(), Movie.id.asc())
            .limit(5)
            .all()
        )
        top_watchlisted = []
        if wl_rows:
            wl_movies = serialize_movies(
                [m for m, _ in wl_rows], user_id=admin_user_id
            )
            for item, (_, wl_count) in zip(wl_movies, wl_rows):
                item["watchlist_count"] = int(wl_count)
                top_watchlisted.append(item)

        # Most watched with counts
        watched_rows = (
            db.session.query(Movie, func.count(UserMovie.id).label("w_count"))
            .join(UserMovie, UserMovie.movie_id == Movie.id)
            .filter(UserMovie.watched.is_(True))
            .group_by(Movie.id)
            .order_by(func.count(UserMovie.id).desc(), Movie.id.asc())
            .limit(5)
            .all()
        )
        top_watched = []
        if watched_rows:
            w_movies = serialize_movies(
                [m for m, _ in watched_rows], user_id=admin_user_id
            )
            for item, (_, w_count) in zip(w_movies, watched_rows):
                item["watched_count"] = int(w_count)
                top_watched.append(item)

        # Top user-rated movies
        top_rated_rows = (
            db.session.query(Movie)
            .join(UserMovie, UserMovie.movie_id == Movie.id)
            .filter(UserMovie.rating.isnot(None))
            .group_by(Movie.id)
            .order_by(
                func.avg(UserMovie.rating).desc(),
                func.count(UserMovie.rating).desc(),
                Movie.id.asc(),
            )
            .limit(5)
            .all()
        )
        top_rated = serialize_movies(top_rated_rows, user_id=admin_user_id)

        # Rating distribution (1..10)
        dist_rows = (
            db.session.query(UserMovie.rating, func.count(UserMovie.id))
            .filter(UserMovie.rating.isnot(None))
            .group_by(UserMovie.rating)
            .all()
        )
        dist_map = {int(r): int(c) for r, c in dist_rows if r is not None}
        rating_distribution = [
            {"rating": score, "count": dist_map.get(score, 0)}
            for score in range(1, 11)
        ]

        # Genre breakdown (catalog count & watched activity)
        genre_catalog_counter: Counter[str] = Counter()
        for (genre_str,) in Movie.query.with_entities(Movie.genre).all():
            for g in parse_genres(genre_str):
                genre_catalog_counter[g] += 1

        genre_watch_counter: Counter[str] = Counter()
        watched_genre_rows = (
            db.session.query(Movie.genre)
            .join(UserMovie, UserMovie.movie_id == Movie.id)
            .filter(UserMovie.watched.is_(True))
            .all()
        )
        for (genre_str,) in watched_genre_rows:
            for g in parse_genres(genre_str):
                genre_watch_counter[g] += 1

        genre_breakdown = [
            {
                "genre": g,
                "movie_count": count,
                "watched_count": genre_watch_counter.get(g, 0),
            }
            for g, count in genre_catalog_counter.most_common(10)
        ]

        # Language breakdown (top 8)
        lang_rows = (
            db.session.query(
                Movie.original_language, func.count(Movie.id).label("cnt")
            )
            .group_by(Movie.original_language)
            .order_by(func.count(Movie.id).desc())
            .limit(8)
            .all()
        )
        language_breakdown = [
            {"language": lang or "unknown", "count": int(cnt)}
            for lang, cnt in lang_rows
        ]

        # Recent community reviews
        recent_review_rows = (
            UserMovie.query.filter(
                UserMovie.review.isnot(None), func.trim(UserMovie.review) != ""
            )
            .order_by(UserMovie.updated_at.desc(), UserMovie.id.desc())
            .limit(8)
            .all()
        )
        recent_reviews = [
            {
                "id": um.id,
                "username": um.user.username if um.user else "User",
                "movie_id": um.movie_id,
                "movie_title": um.movie.title if um.movie else "Movie",
                "rating": um.rating,
                "review": um.review,
                "updated_at": (
                    um.updated_at.isoformat() if um.updated_at else None
                ),
            }
            for um in recent_review_rows
        ]

        # Per-user activity summary
        user_counts_rows = (
            db.session.query(
                UserMovie.user_id,
                func.sum(case((UserMovie.watched.is_(True), 1), else_=0)).label(
                    "watched_count"
                ),
                func.sum(
                    case((UserMovie.in_watchlist.is_(True), 1), else_=0)
                ).label("watchlist_count"),
                func.sum(
                    case((UserMovie.rating.isnot(None), 1), else_=0)
                ).label("ratings_count"),
                func.sum(
                    case(
                        (
                            (UserMovie.review.isnot(None))
                            & (func.trim(UserMovie.review) != ""),
                            1,
                        ),
                        else_=0,
                    )
                ).label("reviews_count"),
            )
            .group_by(UserMovie.user_id)
            .all()
        )
        counts_map = {
            row.user_id: (
                int(row.watched_count or 0),
                int(row.watchlist_count or 0),
                int(row.ratings_count or 0),
                int(row.reviews_count or 0),
            )
            for row in user_counts_rows
        }

        users_data = []
        for u in User.query.order_by(User.id.asc()).all():
            w_cnt, wl_cnt, r_cnt, rev_cnt = counts_map.get(u.id, (0, 0, 0, 0))
            users_data.append(
                {
                    "id": u.id,
                    "username": u.username,
                    "email": u.email,
                    "role": u.role,
                    "preferred_genres": parse_genres(u.preferred_genres),
                    "watched_count": w_cnt,
                    "watchlist_count": wl_cnt,
                    "ratings_count": r_cnt,
                    "reviews_count": rev_cnt,
                    "created_at": (
                        u.created_at.isoformat() if u.created_at else None
                    ),
                }
            )

        return {
            "metrics": metrics,
            "top_watchlisted": top_watchlisted,
            "top_watched": top_watched,
            "top_rated": top_rated,
            "rating_distribution": rating_distribution,
            "genre_breakdown": genre_breakdown,
            "language_breakdown": language_breakdown,
            "recent_reviews": recent_reviews,
            "users": users_data,
        }, 200
