import os

from flask import Flask
from flask_migrate import Migrate

from app.blueprints import register_blueprints
from app.core.config import config_by_name
from app.core.errors import register_error_handlers
from app.extensions import db, jwt


def create_app(config_name: str | None = None) -> Flask:
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    config_class = config_by_name.get(config_name, config_by_name["development"])

    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    jwt.init_app(app)

    Migrate(app, db)

    from app import models  # noqa: F401

    register_blueprints(app)
    register_error_handlers(app)

    return app