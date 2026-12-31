from flask import Flask
from flask_cors import CORS
from app.config.settings import Config
from app.models.database import init_db
from app.routes.health import health_bp
from app.routes.scans import scans_bp
from app.routes.ai_security import ai_bp
from app.routes.risk import risk_bp
from app.routes.pipeline import pipeline_bp
def create_app() -> Flask:
    """Application factory for initializing the SentinelFlow Flask backend."""
    app = Flask(__name__)
    app.config.from_object(Config)
    # Ensure SQLite schema exists on startup
    init_db()
    # Enable CORS for local frontend communication
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    # Register API blueprints
    app.register_blueprint(health_bp)
    app.register_blueprint(scans_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(risk_bp)
    app.register_blueprint(pipeline_bp)
    return app
