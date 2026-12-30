from datetime import datetime, timezone
from flask import Blueprint, jsonify
from app.config.settings import Config
health_bp = Blueprint("health", __name__)
@health_bp.route("/api/health", methods=["GET"])
def health_check():
    """Return service health metadata for monitoring and CI/CD readiness checks."""
    return jsonify({
        "status": "healthy",
        "service": Config.APP_NAME,
        "version": Config.VERSION,
        "environment": Config.FLASK_ENV,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "modules": {
            "core_api": "active",
            "sast_scanner": "planned",
            "ai_integrity": "planned",
            "container_scanner": "planned",
            "risk_engine": "planned"
        }
    }), 200
