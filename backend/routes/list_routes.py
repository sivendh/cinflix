"""User custom movie list CRUD and shareable public list routes."""

from flask import request
from flask_jwt_extended import jwt_required
from flask_restful import Resource

from auth import get_optional_user_id, get_required_user_id
from models import CustomList, CustomListItem, Movie, db
from services import serialize_movies


def _serialize_custom_list(
    custom_list: CustomList, viewer_id: int | None = None
) -> dict:
    """Serialize a CustomList ORM instance including its ordered movies."""
    ordered_items = sorted(
        custom_list.items,
        key=lambda item: (
            item.added_at.timestamp() if item.added_at else 0.0,
            item.id,
        ),
        reverse=True,
    )
    movies_orm = [item.movie for item in ordered_items if item.movie is not None]
    return {
        "id": custom_list.id,
        "name": custom_list.name,
        "description": custom_list.description,
        "is_public": bool(custom_list.is_public),
        "owner_username": (
            custom_list.user.username if custom_list.user else "Member"
        ),
        "is_owner": viewer_id is not None and custom_list.user_id == viewer_id,
        "created_at": (
            custom_list.created_at.isoformat() if custom_list.created_at else None
        ),
        "movie_count": len(movies_orm),
        "movies": serialize_movies(movies_orm, user_id=viewer_id),
    }


def _get_owned_list_or_404(
    list_id: int, user_id: int
) -> tuple[CustomList | None, tuple[dict, int] | None]:
    """Fetch a CustomList owned by user_id or return a 404 response tuple."""
    custom_list = CustomList.query.filter_by(id=list_id, user_id=user_id).first()
    if custom_list is None:
        return None, ({"message": "List not found"}, 404)
    return custom_list, None


class CustomListCollectionResource(Resource):
    """List all custom lists for the current user or create a new custom list."""

    @jwt_required()
    def get(self):
        user_id = get_required_user_id()
        lists = (
            CustomList.query.filter_by(user_id=user_id)
            .order_by(CustomList.created_at.desc(), CustomList.id.desc())
            .all()
        )
        return {
            "lists": [_serialize_custom_list(lst, user_id) for lst in lists]
        }, 200

    @jwt_required()
    def post(self):
        user_id = get_required_user_id()
        data = request.get_json(silent=True) or {}
        name = (data.get("name") or "").strip()
        description = (data.get("description") or "").strip()
        is_public = bool(data.get("is_public", False))

        if not name:
            return {"message": "List name is required"}, 400

        custom_list = CustomList(
            user_id=user_id,
            name=name,
            description=description,
            is_public=is_public,
        )
        db.session.add(custom_list)
        db.session.commit()
        return {"list": _serialize_custom_list(custom_list, user_id)}, 201


class CustomListDetailResource(Resource):
    """View a public/owned list, update list metadata/visibility, or delete it."""

    @jwt_required(optional=True)
    def get(self, list_id: int):
        viewer_id = get_optional_user_id()
        custom_list = CustomList.query.filter_by(id=list_id).first()
        if custom_list is None:
            return {"message": "List not found"}, 404

        if not custom_list.is_public and custom_list.user_id != viewer_id:
            return {"message": "This list is private"}, 403

        return {"list": _serialize_custom_list(custom_list, viewer_id)}, 200

    @jwt_required()
    def put(self, list_id: int):
        user_id = get_required_user_id()
        custom_list, err = _get_owned_list_or_404(list_id, user_id)
        if err is not None:
            return err

        data = request.get_json(silent=True) or {}
        if "name" in data:
            name = (data.get("name") or "").strip()
            if not name:
                return {"message": "List name cannot be empty"}, 400
            custom_list.name = name
        if "description" in data:
            custom_list.description = (data.get("description") or "").strip()
        if "is_public" in data:
            custom_list.is_public = bool(data["is_public"])

        db.session.commit()
        return {"list": _serialize_custom_list(custom_list, user_id)}, 200

    @jwt_required()
    def delete(self, list_id: int):
        user_id = get_required_user_id()
        custom_list, err = _get_owned_list_or_404(list_id, user_id)
        if err is not None:
            return err

        db.session.delete(custom_list)
        db.session.commit()
        return {"message": "List deleted"}, 200


class CustomListMoviesResource(Resource):
    """Add a movie to a custom list owned by the current user."""

    @jwt_required()
    def post(self, list_id: int):
        user_id = get_required_user_id()
        custom_list, err = _get_owned_list_or_404(list_id, user_id)
        if err is not None:
            return err

        data = request.get_json(silent=True) or {}
        raw_movie_id = data.get("movie_id")
        try:
            movie_id = int(raw_movie_id)
        except (TypeError, ValueError):
            return {"message": "movie_id must be a valid integer"}, 400

        if Movie.query.filter_by(id=movie_id).first() is None:
            return {"message": "Movie not found"}, 404

        existing = CustomListItem.query.filter_by(
            list_id=custom_list.id, movie_id=movie_id
        ).first()
        if existing is None:
            item = CustomListItem(list_id=custom_list.id, movie_id=movie_id)
            db.session.add(item)
            db.session.commit()

        return {"list": _serialize_custom_list(custom_list, user_id)}, 200


class CustomListMovieItemResource(Resource):
    """Remove a movie from a custom list owned by the current user."""

    @jwt_required()
    def delete(self, list_id: int, movie_id: int):
        user_id = get_required_user_id()
        custom_list, err = _get_owned_list_or_404(list_id, user_id)
        if err is not None:
            return err

        item = CustomListItem.query.filter_by(
            list_id=custom_list.id, movie_id=movie_id
        ).first()
        if item is None:
            return {"message": "Movie not in list"}, 404

        db.session.delete(item)
        db.session.commit()
        return {
            "message": "Movie removed from list",
            "list": _serialize_custom_list(custom_list, user_id),
        }, 200
