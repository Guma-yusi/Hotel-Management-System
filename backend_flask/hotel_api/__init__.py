from flask import Flask, jsonify
from flask_cors import CORS
from pymysql import IntegrityError

from .config import Config
from .db import init_app as init_db
from .routes.auth import auth_bp
from .routes.bookings import bookings_bp
from .routes.guests import guests_bp
from .routes.rooms import rooms_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config())

    CORS(app, supports_credentials=True)
    init_db(app)

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(rooms_bp, url_prefix="/api/rooms")
    app.register_blueprint(guests_bp, url_prefix="/api/guests")
    app.register_blueprint(bookings_bp, url_prefix="/api/bookings")

    @app.get("/api/health")
    def health_check():
        return jsonify({"success": True, "message": "Flask backend is running"})

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(error):
        return jsonify({"success": False, "message": str(error)}), 400

    @app.errorhandler(404)
    def handle_not_found(_error):
        return jsonify({"success": False, "message": "接口不存在"}), 404

    return app
