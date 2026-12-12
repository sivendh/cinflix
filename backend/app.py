"""Cinflix Flask application factory and entry point."""

import os
from typing import Any, Optional

from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_restful import Api

from config.config import Config
from models import db
from routes import register_routes
from services import MovieRecommender, init_db


def create_app(test_config: Optional[dict[str, Any]] = None) -> Flask:
    """Create and configure the Cinflix Flask application."""
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    if "SQLALCHEMY_DATABASE_URI" not in app.config:
        app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{app.config['DATABASE']}"

    CORS(app)
    JWTManager(app)
    db.init_app(app)

    init_db(app, app.config["CSV_PATH"])

    recommender = MovieRecommender()
    with app.app_context():
        recommender.refresh()
    app.extensions["recommender"] = recommender

    api = Api(app)
    register_routes(api)

    return app


if __name__ == "__main__":
    application = create_app()
    port = int(os.environ.get("PORT", 5000))
    application.run(host="0.0.0.0", port=port, debug=True)
