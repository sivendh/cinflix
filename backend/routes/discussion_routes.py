"""Movie discussion forum routes."""

from flask import request
from flask_jwt_extended import jwt_required
from flask_restful import Resource
from sqlalchemy import or_

from auth import get_optional_user_id, get_required_user_id
from models import (
    DiscussionReply,
    DiscussionThread,
    DiscussionVote,
    Movie,
    User,
    db,
)


def _serialize_reply(reply: DiscussionReply) -> dict:
    return {
        "id": reply.id,
        "thread_id": reply.thread_id,
        "user_id": reply.user_id,
        "username": reply.author.username if reply.author else "Member",
        "body": reply.body,
        "created_at": reply.created_at.isoformat() if reply.created_at else None,
    }


def _serialize_thread(
    thread: DiscussionThread,
    user_id: int | None = None,
    include_replies: bool = False,
) -> dict:
    upvotes = len(thread.votes)
    has_upvoted = (
        any(v.user_id == user_id for v in thread.votes)
        if user_id is not None
        else False
    )
    payload = {
        "id": thread.id,
        "movie_id": thread.movie_id,
        "movie_title": thread.movie.title if thread.movie else "Movie",
        "movie_poster_url": thread.movie.poster_url if thread.movie else "",
        "user_id": thread.user_id,
        "username": thread.author.username if thread.author else "Member",
        "title": thread.title,
        "body": thread.body,
        "has_spoilers": bool(thread.has_spoilers),
        "upvotes": upvotes,
        "has_upvoted": has_upvoted,
        "reply_count": len(thread.replies),
        "created_at": thread.created_at.isoformat() if thread.created_at else None,
    }
    if include_replies:
        sorted_replies = sorted(
            thread.replies,
            key=lambda r: (r.created_at.timestamp() if r.created_at else 0.0, r.id),
        )
        payload["replies"] = [_serialize_reply(r) for r in sorted_replies]
    return payload


def _can_moderate(user_id: int, owner_id: int) -> bool:
    if user_id == owner_id:
        return True
    user = User.query.filter_by(id=user_id).first()
    return bool(user and user.role == "admin")


class DiscussionListResource(Resource):
    """List discussion threads or create a new discussion thread."""

    @jwt_required(optional=True)
    def get(self):
        user_id = get_optional_user_id()
        movie_id_raw = request.args.get("movie_id")
        q = (request.args.get("q") or "").strip()
        sort_key = (request.args.get("sort") or "newest").strip().lower()

        query = DiscussionThread.query
        if movie_id_raw:
            try:
                query = query.filter_by(movie_id=int(movie_id_raw))
            except ValueError:
                return {"message": "movie_id must be an integer"}, 400

        if q:
            like_q = f"%{q}%"
            query = query.join(Movie, Movie.id == DiscussionThread.movie_id).filter(
                or_(
                    DiscussionThread.title.ilike(like_q),
                    DiscussionThread.body.ilike(like_q),
                    Movie.title.ilike(like_q),
                )
            )

        threads = query.order_by(
            DiscussionThread.created_at.desc(), DiscussionThread.id.desc()
        ).all()
        serialized = [
            _serialize_thread(t, user_id=user_id, include_replies=True)
            for t in threads
        ]

        if sort_key == "top":
            serialized.sort(key=lambda t: (-t["upvotes"], -t["reply_count"], -t["id"]))

        return {"threads": serialized}, 200

    @jwt_required()
    def post(self):
        user_id = get_required_user_id()
        data = request.get_json(silent=True) or {}

        try:
            movie_id = int(data.get("movie_id"))
        except (TypeError, ValueError):
            return {"message": "Valid movie_id is required"}, 400

        if Movie.query.filter_by(id=movie_id).first() is None:
            return {"message": "Movie not found"}, 404

        title = (data.get("title") or "").strip()
        body = (data.get("body") or "").strip()
        has_spoilers = bool(data.get("has_spoilers", False))

        if not title or not body:
            return {"message": "title and body are required"}, 400

        thread = DiscussionThread(
            movie_id=movie_id,
            user_id=user_id,
            title=title,
            body=body,
            has_spoilers=has_spoilers,
        )
        db.session.add(thread)
        db.session.commit()
        return {
            "thread": _serialize_thread(thread, user_id=user_id, include_replies=True)
        }, 201


class DiscussionDetailResource(Resource):
    """Fetch a single thread with replies or delete a thread (author/admin)."""

    @jwt_required(optional=True)
    def get(self, thread_id: int):
        user_id = get_optional_user_id()
        thread = DiscussionThread.query.filter_by(id=thread_id).first()
        if thread is None:
            return {"message": "Discussion thread not found"}, 404
        return {
            "thread": _serialize_thread(thread, user_id=user_id, include_replies=True)
        }, 200

    @jwt_required()
    def delete(self, thread_id: int):
        user_id = get_required_user_id()
        thread = DiscussionThread.query.filter_by(id=thread_id).first()
        if thread is None:
            return {"message": "Discussion thread not found"}, 404
        if not _can_moderate(user_id, thread.user_id):
            return {"message": "Permission denied"}, 403
        db.session.delete(thread)
        db.session.commit()
        return {"message": "Discussion thread deleted"}, 200


class DiscussionVoteResource(Resource):
    """Toggle upvote on a discussion thread."""

    @jwt_required()
    def post(self, thread_id: int):
        user_id = get_required_user_id()
        thread = DiscussionThread.query.filter_by(id=thread_id).first()
        if thread is None:
            return {"message": "Discussion thread not found"}, 404

        existing = DiscussionVote.query.filter_by(
            thread_id=thread_id, user_id=user_id
        ).first()
        if existing is not None:
            db.session.delete(existing)
            has_upvoted = False
        else:
            db.session.add(DiscussionVote(thread_id=thread_id, user_id=user_id))
            has_upvoted = True

        db.session.commit()
        upvotes = DiscussionVote.query.filter_by(thread_id=thread_id).count()
        return {"upvotes": upvotes, "has_upvoted": has_upvoted}, 200


class DiscussionReplyListResource(Resource):
    """Add a reply to a discussion thread."""

    @jwt_required()
    def post(self, thread_id: int):
        user_id = get_required_user_id()
        thread = DiscussionThread.query.filter_by(id=thread_id).first()
        if thread is None:
            return {"message": "Discussion thread not found"}, 404

        data = request.get_json(silent=True) or {}
        body = (data.get("body") or "").strip()
        if not body:
            return {"message": "Reply body is required"}, 400

        reply = DiscussionReply(
            thread_id=thread_id, user_id=user_id, body=body
        )
        db.session.add(reply)
        db.session.commit()
        return {"reply": _serialize_reply(reply)}, 201


class DiscussionReplyDetailResource(Resource):
    """Delete a reply (author/admin)."""

    @jwt_required()
    def delete(self, reply_id: int):
        user_id = get_required_user_id()
        reply = DiscussionReply.query.filter_by(id=reply_id).first()
        if reply is None:
            return {"message": "Reply not found"}, 404
        if not _can_moderate(user_id, reply.user_id):
            return {"message": "Permission denied"}, 403
        db.session.delete(reply)
        db.session.commit()
        return {"message": "Reply deleted"}, 200
