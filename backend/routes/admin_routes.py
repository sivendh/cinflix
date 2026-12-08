"""Admin analytics dashboard routes."""

from flask_restful import Resource
from sqlalchemy import case, func

from auth import get_required_user_id, role_required
from models import CustomList, Movie, User, UserMovie, db
from services import serialize_movies


class AdminDashboardResource(Resource):
    """Return platform metrics, top movies, and user overview for admins."""

    @role_required("admin")
    def get(self):
        admin_user_id = get_required_user_id()

        metrics = {
            "total_movies": Movie.query.count(),
            "total_users": User.query.count(),
            "total_ratings": UserMovie.query.filter(
                UserMovie.rating.isnot(None)
            ).count(),
            "total_reviews": UserMovie.query.filter(
                UserMovie.review.isnot(None), func.trim(UserMovie.review) != ""
            ).count(),
            "total_lists": CustomList.query.count(),
        }

        top_watchlisted_rows = (
            db.session.query(Movie)
            .join(UserMovie, UserMovie.movie_id == Movie.id)
            .filter(UserMovie.in_watchlist.is_(True))
            .group_by(Movie.id)
            .order_by(func.count(UserMovie.id).desc(), Movie.id.asc())
            .limit(5)
            .all()
        )
        top_watchlisted = serialize_movies(
            top_watchlisted_rows, user_id=admin_user_id
        )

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

        user_counts_rows = (
            db.session.query(
                UserMovie.user_id,
                func.sum(case((UserMovie.watched.is_(True), 1), else_=0)).label(
                    "watched_count"
                ),
                func.sum(
                    case((UserMovie.in_watchlist.is_(True), 1), else_=0)
                ).label("watchlist_count"),
            )
            .group_by(UserMovie.user_id)
            .all()
        )
        counts_map = {
            row.user_id: (
                int(row.watched_count or 0),
                int(row.watchlist_count or 0),
            )
            for row in user_counts_rows
        }

        users_data = []
        for u in User.query.order_by(User.id.asc()).all():
            watched_count, watchlist_count = counts_map.get(u.id, (0, 0))
            users_data.append(
                {
                    "id": u.id,
                    "username": u.username,
                    "email": u.email,
                    "role": u.role,
                    "watched_count": watched_count,
                    "watchlist_count": watchlist_count,
                    "created_at": (
                        u.created_at.isoformat() if u.created_at else None
                    ),
                }
            )

        return {
            "metrics": metrics,
            "top_watchlisted": top_watchlisted,
            "top_rated": top_rated,
            "users": users_data,
        }, 200
