from flask import Flask
from flask_cors import CORS

from api.exceptions import register_handlers
from api.extensions import db
from api.routes import api_bp


def create_app(config):
    app = Flask(__name__)
    app.config.from_object(config)
    db.init_app(app)
    CORS(app)
    app.register_blueprint(api_bp, url_prefix="/api")
    register_handlers(app)

    @app.route("/")
    def home():
        return f"Welcome to Location Service"

    return app
