"""Authentication and user profile routes."""

from flask import request
from flask_jwt_extended import create_access_token, jwt_required
from flask_restful import Resource
from sqlalchemy import func, or_

from auth import get_required_user_id, get_user_or_404
from models import User, db, parse_genres


class RegisterResource(Resource):
    """Register a new standard user account."""

    def post(self):
        data = request.get_json(silent=True) or {}
        username = (data.get("username") or "").strip()
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""
        genres_str = ", ".join(parse_genres(data.get("preferred_genres")))

        if not username or not email or not password:
            return {"message": "username, email, and password are required"}, 400

        existing_user = User.query.filter(
            or_(User.username == username, func.lower(User.email) == email)
        ).first()
        if existing_user:
            return {"message": "Username or email already exists"}, 409

        user = User(
            username=username,
            email=email,
            role="user",
            preferred_genres=genres_str,
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        token = create_access_token(identity=str(user.id))
        return {"access_token": token, "user": user.to_dict()}, 201


class LoginResource(Resource):
    """Authenticate an existing user by email or username."""

    def post(self):
        data = request.get_json(silent=True) or {}
        identifier = (
            data.get("email") or data.get("username") or ""
        ).strip()
        password = data.get("password") or ""

        if not identifier or not password:
            return {"message": "email/username and password are required"}, 400

        user = User.query.filter(
            or_(
                func.lower(User.email) == identifier.lower(),
                User.username == identifier,
            )
        ).first()

        if user is None or not user.check_password(password):
            return {"message": "Invalid credentials"}, 401

        token = create_access_token(identity=str(user.id))
        return {"access_token": token, "user": user.to_dict()}, 200


class MeResource(Resource):
    """Return the currently authenticated user's profile."""

    @jwt_required()
    def get(self):
        user_id = get_required_user_id()
        user, err = get_user_or_404(user_id)
        if err is not None:
            return err
        return {"user": user.to_dict()}, 200


class PreferencesResource(Resource):
    """Update the authenticated user's preferred genres."""

    @jwt_required()
    def put(self):
        user_id = get_required_user_id()
        data = request.get_json(silent=True) or {}
        if "preferred_genres" not in data:
            return {"message": "preferred_genres is required"}, 400

        user, err = get_user_or_404(user_id)
        if err is not None:
            return err

        user.preferred_genres = ", ".join(parse_genres(data.get("preferred_genres")))
        db.session.commit()
        return {"user": user.to_dict()}, 200


class ProfileUpdateResource(Resource):
    """Update authenticated user's username, email, preferred genres, and optional password."""

    @jwt_required()
    def put(self):
        user_id = get_required_user_id()
        user, err = get_user_or_404(user_id)
        if err is not None:
            return err

        data = request.get_json(silent=True) or {}
        username = (data.get("username") or "").strip()
        email = (data.get("email") or "").strip().lower()

        if "username" in data:
            if not username:
                return {"message": "username cannot be empty"}, 400
            dup_user = User.query.filter(
                User.username == username, User.id != user.id
            ).first()
            if dup_user:
                return {"message": "Username is already taken"}, 409
            user.username = username

        if "email" in data:
            if not email:
                return {"message": "email cannot be empty"}, 400
            dup_email = User.query.filter(
                func.lower(User.email) == email, User.id != user.id
            ).first()
            if dup_email:
                return {"message": "Email is already taken"}, 409
            user.email = email

        if "preferred_genres" in data:
            user.preferred_genres = ", ".join(
                parse_genres(data.get("preferred_genres"))
            )

        new_password = data.get("new_password") or ""
        if new_password:
            current_password = data.get("current_password") or ""
            if not current_password or not user.check_password(current_password):
                return {"message": "Current password is incorrect"}, 400
            if len(new_password) < 4:
                return {"message": "New password must be at least 4 characters"}, 400
            user.set_password(new_password)

        db.session.commit()
        return {"user": user.to_dict(), "message": "Profile updated"}, 200
