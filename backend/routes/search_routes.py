"""Global quick-search palette endpoint across movies, discussions, lists, and rooms."""

from flask import request
from flask_jwt_extended import jwt_required
from flask_restful import Resource
from sqlalchemy import or_

from auth import get_optional_user_id
from models import (
    CustomList,
    DiscussionThread,
    Movie,
    RoomMember,
    WatchRoom,
    parse_genres,
)


class QuickSearchResource(Resource):
    """Search movies, discussion threads, public lists, and joined watch rooms."""

    @jwt_required(optional=True)
    def get(self):
        user_id = get_optional_user_id()
        q = (request.args.get("q") or "").strip()
        if not q:
            return {
                "movies": [],
                "discussions": [],
                "lists": [],
                "rooms": [],
            }, 200

        like_q = f"%{q}%"

        movie_rows = (
            Movie.query.filter(
                or_(Movie.title.ilike(like_q), Movie.overview.ilike(like_q))
            )
            .order_by(Movie.popularity.desc(), Movie.id.asc())
            .limit(6)
            .all()
        )
        movies = [
            {
                "id": m.id,
                "title": m.title,
                "release_date": m.release_date,
                "poster_url": m.poster_url,
                "vote_average": m.vote_average,
                "genres": parse_genres(m.genre)[:2],
            }
            for m in movie_rows
        ]

        thread_rows = (
            DiscussionThread.query.join(
                Movie, Movie.id == DiscussionThread.movie_id
            )
            .filter(
                or_(
                    DiscussionThread.title.ilike(like_q),
                    Movie.title.ilike(like_q),
                )
            )
            .order_by(DiscussionThread.created_at.desc())
            .limit(4)
            .all()
        )
        discussions = [
            {
                "id": t.id,
                "movie_id": t.movie_id,
                "movie_title": t.movie.title if t.movie else "Movie",
                "title": t.title,
                "upvotes": len(t.votes),
            }
            for t in thread_rows
        ]

        list_rows = (
            CustomList.query.filter(
                CustomList.is_public.is_(True),
                or_(
                    CustomList.name.ilike(like_q),
                    CustomList.description.ilike(like_q),
                ),
            )
            .order_by(CustomList.created_at.desc())
            .limit(4)
            .all()
        )
        lists = [
            {
                "id": lst.id,
                "name": lst.name,
                "owner_username": lst.user.username if lst.user else "Member",
                "movie_count": len(lst.items),
            }
            for lst in list_rows
        ]

        rooms = []
        if user_id is not None:
            room_ids = [
                rm.room_id
                for rm in RoomMember.query.filter_by(user_id=user_id).all()
            ]
            if room_ids:
                room_rows = (
                    WatchRoom.query.filter(
                        WatchRoom.id.in_(room_ids),
                        or_(
                            WatchRoom.name.ilike(like_q),
                            WatchRoom.code.ilike(like_q),
                        ),
                    )
                    .order_by(WatchRoom.created_at.desc())
                    .limit(4)
                    .all()
                )
                rooms = [
                    {"id": r.id, "name": r.name, "code": r.code}
                    for r in room_rows
                ]

        return {
            "movies": movies,
            "discussions": discussions,
            "lists": lists,
            "rooms": rooms,
        }, 200
