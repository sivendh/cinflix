"""Family / Group Watch Room routes."""

import secrets
import string

from flask import request
from flask_jwt_extended import jwt_required
from flask_restful import Resource

from auth import get_recommender, get_required_user_id
from models import (
    Movie,
    RoomMember,
    RoomMovie,
    RoomVote,
    User,
    UserMovie,
    WatchRoom,
    db,
    parse_genres,
)
from routes.user_movie_routes import _extract_user_signals
from services import fetch_movies_by_ids

FAMILY_ALLOWED = {"Family", "Animation", "Adventure", "Comedy", "Fantasy"}
FAMILY_BLOCKED = {"Horror"}


def _generate_room_code() -> str:
    alphabet = string.ascii_uppercase + string.digits
    for _ in range(10):
        suffix = "".join(secrets.choice(alphabet) for _ in range(4))
        code = f"FAM-{suffix}"
        if WatchRoom.query.filter_by(code=code).first() is None:
            return code
    return f"FAM-{secrets.token_hex(3).upper()}"


def _get_room_and_check_member(
    code: str, user_id: int
) -> tuple[WatchRoom | None, tuple[dict, int] | None]:
    room = WatchRoom.query.filter_by(code=code.strip().upper()).first()
    if room is None:
        return None, ({"message": "Watch room not found"}, 404)
    member = RoomMember.query.filter_by(
        room_id=room.id, user_id=user_id
    ).first()
    if member is None:
        return None, ({"message": "You are not a member of this room"}, 403)
    return room, None


def _serialize_room_summary(room: WatchRoom, user_id: int) -> dict:
    member_count = RoomMember.query.filter_by(room_id=room.id).count()
    candidate_count = RoomMovie.query.filter_by(
        room_id=room.id, status="candidate"
    ).count()
    watched_count = RoomMovie.query.filter_by(
        room_id=room.id, status="watched"
    ).count()
    return {
        "id": room.id,
        "name": room.name,
        "code": room.code,
        "family_friendly": bool(room.family_friendly),
        "preferred_genres": parse_genres(room.preferred_genres),
        "host_id": room.host_id,
        "is_host": room.host_id == user_id,
        "member_count": member_count,
        "candidate_count": candidate_count,
        "watched_count": watched_count,
        "created_at": room.created_at.isoformat() if room.created_at else None,
    }


def _populate_group_suggestions(
    room: WatchRoom, limit: int = 6, replace_unvoted: bool = False
) -> int:
    """Use MovieRecommender to add group-tailored candidates into the room."""
    if replace_unvoted:
        unvoted_candidates = RoomMovie.query.filter_by(
            room_id=room.id, status="candidate"
        ).all()
        deleted_any = False
        for rm in unvoted_candidates:
            if not rm.votes:
                db.session.delete(rm)
                deleted_any = True
        if deleted_any:
            db.session.commit()

    members = RoomMember.query.filter_by(room_id=room.id).all()
    member_ids = [m.user_id for m in members]
    users = User.query.filter(User.id.in_(member_ids)).all()
    room_genres = parse_genres(room.preferred_genres)
    room_genres_set = set(room_genres)

    profiles = []
    combined_excluded: set[int] = set()
    for u in users:
        um_rows = UserMovie.query.filter_by(user_id=u.id).all()
        ex, pos, neg = _extract_user_signals(um_rows)
        combined_excluded.update(ex)
        genres = room_genres if room_genres else parse_genres(u.preferred_genres)
        if room.family_friendly and not room_genres:
            genres = [g for g in genres if g not in FAMILY_BLOCKED]
            if not any(g in FAMILY_ALLOWED for g in genres):
                genres = list(dict.fromkeys(["Family", "Animation", *genres]))
        profiles.append(
            {
                "preferred_genres": genres,
                "positive_movie_weights": pos,
                "negative_movie_ids": neg,
            }
        )

    if room_genres:
        profiles.append({"preferred_genres": room_genres})

    existing_room_movie_ids = {
        rm.movie_id for rm in RoomMovie.query.filter_by(room_id=room.id).all()
    }
    combined_excluded.update(existing_room_movie_ids)

    recommender = get_recommender()
    fetch_limit = limit * 12 if (room_genres or room.family_friendly) else limit
    triples = recommender.recommend_for_users(
        profiles=profiles,
        excluded_movie_ids=combined_excluded,
        limit=fetch_limit,
    )

    raw_ids = [mid for mid, _, _ in triples]
    candidate_ids: list[int] = []
    if raw_ids and (room_genres_set or room.family_friendly):
        movie_rows = Movie.query.filter(Movie.id.in_(raw_ids)).all()
        movie_map = {m.id: m for m in movie_rows}
        for mid in raw_ids:
            m = movie_map.get(mid)
            if m is None:
                continue
            m_genres = set(parse_genres(m.genre))
            if room_genres_set and not (room_genres_set & m_genres):
                continue
            if room.family_friendly:
                if (FAMILY_BLOCKED & m_genres) and not (FAMILY_BLOCKED & room_genres_set):
                    continue
                if not room_genres_set and not (FAMILY_ALLOWED & m_genres):
                    continue
            candidate_ids.append(mid)
            if len(candidate_ids) >= limit:
                break

        if len(candidate_ids) < limit and room_genres:
            needed = limit - len(candidate_ids)
            already = set(candidate_ids) | combined_excluded
            fallback_rows = (
                Movie.query.filter(
                    Movie.genre.ilike(f"%{room_genres[0]}%")
                )
                .order_by(Movie.popularity.desc())
                .limit(limit * 4)
                .all()
            )
            for m in fallback_rows:
                if m.id in already:
                    continue
                m_genres = set(parse_genres(m.genre))
                if not (room_genres_set & m_genres):
                    continue
                candidate_ids.append(m.id)
                already.add(m.id)
                needed -= 1
                if needed <= 0:
                    break
    else:
        candidate_ids = raw_ids[:limit]

    added = 0
    for mid in candidate_ids:
        if mid in existing_room_movie_ids:
            continue
        db.session.add(
            RoomMovie(
                room_id=room.id,
                movie_id=mid,
                added_by=room.host_id,
                status="candidate",
            )
        )
        added += 1

    if added:
        db.session.commit()
    return added


class WatchRoomListResource(Resource):
    """List rooms the user belongs to, or create a new watch room."""

    @jwt_required()
    def get(self):
        user_id = get_required_user_id()
        memberships = RoomMember.query.filter_by(user_id=user_id).all()
        room_ids = [m.room_id for m in memberships]
        if not room_ids:
            return {"rooms": []}, 200
        rooms = (
            WatchRoom.query.filter(WatchRoom.id.in_(room_ids))
            .order_by(WatchRoom.created_at.desc(), WatchRoom.id.desc())
            .all()
        )
        return {
            "rooms": [_serialize_room_summary(r, user_id) for r in rooms]
        }, 200

    @jwt_required()
    def post(self):
        user_id = get_required_user_id()
        data = request.get_json(silent=True) or {}
        name = (data.get("name") or "").strip()
        if not name:
            return {"message": "Room name is required"}, 400
        family_friendly = bool(data.get("family_friendly", False))
        genres_str = ", ".join(parse_genres(data.get("preferred_genres")))

        room = WatchRoom(
            name=name,
            code=_generate_room_code(),
            host_id=user_id,
            family_friendly=family_friendly,
            preferred_genres=genres_str,
        )
        db.session.add(room)
        db.session.flush()
        db.session.add(RoomMember(room_id=room.id, user_id=user_id))
        db.session.commit()

        _populate_group_suggestions(room, limit=6)
        return {"room": _serialize_room_summary(room, user_id)}, 201


class WatchRoomJoinResource(Resource):
    """Join an existing watch room via invite code."""

    @jwt_required()
    def post(self):
        user_id = get_required_user_id()
        data = request.get_json(silent=True) or {}
        code = (data.get("code") or "").strip().upper()
        if not code:
            return {"message": "Room code is required"}, 400

        room = WatchRoom.query.filter_by(code=code).first()
        if room is None:
            return {"message": "Watch room not found"}, 404

        existing = RoomMember.query.filter_by(
            room_id=room.id, user_id=user_id
        ).first()
        if existing is None:
            db.session.add(RoomMember(room_id=room.id, user_id=user_id))
            db.session.commit()

        return {"room": _serialize_room_summary(room, user_id)}, 200


class WatchRoomDetailResource(Resource):
    """Get full watch room state (members, candidates, winner, history) or delete room."""

    @jwt_required()
    def get(self, code: str):
        user_id = get_required_user_id()
        room, err = _get_room_and_check_member(code, user_id)
        if err is not None:
            return err

        members_rows = (
            RoomMember.query.filter_by(room_id=room.id)
            .order_by(RoomMember.joined_at.asc())
            .all()
        )
        members = [
            {
                "id": m.user_id,
                "username": m.user.username if m.user else "Member",
                "is_host": m.user_id == room.host_id,
            }
            for m in members_rows
        ]

        room_movies = (
            RoomMovie.query.filter_by(room_id=room.id)
            .order_by(RoomMovie.created_at.desc(), RoomMovie.id.desc())
            .all()
        )
        movie_ids = [rm.movie_id for rm in room_movies]
        serialized_map = {
            m["id"]: m for m in fetch_movies_by_ids(movie_ids, user_id=user_id)
        }

        candidates = []
        watched_history = []
        for rm in room_movies:
            movie_data = serialized_map.get(rm.movie_id)
            if movie_data is None:
                continue
            upvotes = sum(1 for v in rm.votes if v.vote > 0)
            downvotes = sum(1 for v in rm.votes if v.vote < 0)
            score = upvotes - downvotes
            my_vote = next(
                (v.vote for v in rm.votes if v.user_id == user_id), 0
            )
            entry = {
                "id": rm.id,
                "movie_id": rm.movie_id,
                "movie": movie_data,
                "status": rm.status,
                "score": score,
                "upvotes": upvotes,
                "downvotes": downvotes,
                "my_vote": my_vote,
                "added_by_username": (
                    rm.added_by_user.username if rm.added_by_user else "Member"
                ),
            }
            if rm.status == "watched":
                watched_history.append(entry)
            else:
                candidates.append(entry)

        candidates.sort(key=lambda c: (-c["score"], -c["upvotes"], c["id"]))
        winner = candidates[0] if candidates else None

        return {
            "room": _serialize_room_summary(room, user_id),
            "members": members,
            "candidates": candidates,
            "winner": winner,
            "watched_history": watched_history,
        }, 200

    @jwt_required()
    def put(self, code: str):
        user_id = get_required_user_id()
        room, err = _get_room_and_check_member(code, user_id)
        if err is not None:
            return err

        data = request.get_json(silent=True) or {}
        if "preferred_genres" in data:
            room.preferred_genres = ", ".join(
                parse_genres(data.get("preferred_genres"))
            )
        if "family_friendly" in data:
            room.family_friendly = bool(data["family_friendly"])
        db.session.commit()
        return {"room": _serialize_room_summary(room, user_id)}, 200

    @jwt_required()
    def delete(self, code: str):
        user_id = get_required_user_id()
        room, err = _get_room_and_check_member(code, user_id)
        if err is not None:
            return err
        if room.host_id != user_id:
            return {"message": "Only the room host can delete this room"}, 403
        db.session.delete(room)
        db.session.commit()
        return {"message": "Watch room deleted"}, 200


class WatchRoomSuggestResource(Resource):
    """Generate group ML movie suggestions for the watch room."""

    @jwt_required()
    def post(self, code: str):
        user_id = get_required_user_id()
        room, err = _get_room_and_check_member(code, user_id)
        if err is not None:
            return err
        data = request.get_json(silent=True) or {}
        replace_unvoted = bool(data.get("replace", False))
        added = _populate_group_suggestions(
            room, limit=6, replace_unvoted=replace_unvoted
        )
        return {"added_count": added}, 200


class WatchRoomNominateResource(Resource):
    """Nominate a movie into the watch room poll."""

    @jwt_required()
    def post(self, code: str):
        user_id = get_required_user_id()
        room, err = _get_room_and_check_member(code, user_id)
        if err is not None:
            return err

        data = request.get_json(silent=True) or {}
        try:
            movie_id = int(data.get("movie_id"))
        except (TypeError, ValueError):
            return {"message": "Valid movie_id is required"}, 400

        if Movie.query.filter_by(id=movie_id).first() is None:
            return {"message": "Movie not found"}, 404

        existing = RoomMovie.query.filter_by(
            room_id=room.id, movie_id=movie_id
        ).first()
        if existing is not None:
            if existing.status == "watched":
                existing.status = "candidate"
                db.session.commit()
            return {"message": "Movie is already in the room"}, 200

        rm = RoomMovie(
            room_id=room.id,
            movie_id=movie_id,
            added_by=user_id,
            status="candidate",
        )
        db.session.add(rm)
        db.session.flush()
        db.session.add(RoomVote(room_movie_id=rm.id, user_id=user_id, vote=1))
        db.session.commit()
        return {"message": "Movie nominated"}, 201


class WatchRoomVoteResource(Resource):
    """Upvote (+1), veto (-1), or clear (0) vote on a room candidate."""

    @jwt_required()
    def post(self, code: str, movie_id: int):
        user_id = get_required_user_id()
        room, err = _get_room_and_check_member(code, user_id)
        if err is not None:
            return err

        rm = RoomMovie.query.filter_by(
            room_id=room.id, movie_id=movie_id
        ).first()
        if rm is None:
            return {"message": "Movie not found in this room"}, 404

        data = request.get_json(silent=True) or {}
        try:
            vote_val = int(data.get("vote"))
        except (TypeError, ValueError):
            return {"message": "vote must be 1, -1, or 0"}, 400

        if vote_val not in (-1, 0, 1):
            return {"message": "vote must be 1, -1, or 0"}, 400

        existing = RoomVote.query.filter_by(
            room_movie_id=rm.id, user_id=user_id
        ).first()
        if vote_val == 0:
            if existing is not None:
                db.session.delete(existing)
        elif existing is None:
            db.session.add(
                RoomVote(room_movie_id=rm.id, user_id=user_id, vote=vote_val)
            )
        else:
            existing.vote = vote_val

        db.session.commit()
        votes = RoomVote.query.filter_by(room_movie_id=rm.id).all()
        score = sum(1 for v in votes if v.vote > 0) - sum(
            1 for v in votes if v.vote < 0
        )
        return {"score": score, "my_vote": vote_val}, 200


class WatchRoomWatchResource(Resource):
    """Mark a room candidate movie as watched together."""

    @jwt_required()
    def post(self, code: str, movie_id: int):
        user_id = get_required_user_id()
        room, err = _get_room_and_check_member(code, user_id)
        if err is not None:
            return err

        rm = RoomMovie.query.filter_by(
            room_id=room.id, movie_id=movie_id
        ).first()
        if rm is None:
            return {"message": "Movie not found in this room"}, 404

        rm.status = "watched"
        db.session.commit()
        return {"message": "Marked as watched together"}, 200
