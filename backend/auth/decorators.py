"""Shared auth, RBAC decorator, and app extension helpers."""

from functools import wraps
from typing import Optional

from flask import current_app
from flask_jwt_extended import get_jwt_identity, jwt_required

from models import User


def get_recommender():
    """Return the initialized MovieRecommender instance from the Flask app."""
    return current_app.extensions["recommender"]


def get_optional_user_id() -> Optional[int]:
    """Return the authenticated user's integer ID, or None if unauthenticated."""
    identity = get_jwt_identity()
    if identity is None:
        return None
    return int(identity)


def get_required_user_id() -> int:
    """Return the authenticated user's integer ID."""
    return int(get_jwt_identity())


def get_user_or_404(
    user_id: int,
) -> tuple[Optional[User], Optional[tuple[dict, int]]]:
    """Fetch a User ORM instance by ID or return a 404 response tuple."""
    user = User.query.filter_by(id=user_id).first()
    if user is None:
        return None, ({"message": "User not found"}, 404)
    return user, None


def role_required(required_role: str):
    """Decorator enforcing JWT authentication and a matching user role."""

    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            user_id = int(get_jwt_identity())
            user = User.query.filter_by(id=user_id).first()
            if user and user.role == required_role:
                return fn(*args, **kwargs)
            return {"message": "Admin privileges required"}, 403

        return wrapper

    return decorator
