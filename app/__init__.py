from flask import Flask

from app.extensions import db, migrate
from config import DevelopmentConfig


def create_app(config_object=DevelopmentConfig):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    migrate.init_app(app, db)

    from app.routes.citas import bp as citas_bp
    app.register_blueprint(citas_bp)

    return app
