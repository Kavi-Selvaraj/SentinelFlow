from flask import Blueprint, jsonify, request
from app.services.code_scan_service import execute_code_security_suite
scans_bp = Blueprint("scans", __name__)
@scans_bp.route("/api/scans/code", methods=["POST"])
def trigger_code_scan():
    """Trigger SAST, secret detection, and dependency scans on a target directory."""
    payload = request.get_json(silent=True) or {}
    target_dir = payload.get("target_dir", "sample_app")
    # Basic path traversal guard: disallow '..' segments
    if ".." in target_dir or target_dir.startswith(("/", "\\")):
        return jsonify({"error": "Invalid target_dir path"}), 400
    try:
        summary = execute_code_security_suite(target_dir=target_dir)
        return jsonify({"status": "completed", "summary": summary}), 200
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc)}), 404
    except Exception as exc:
        return jsonify({"error": f"Scan execution failed: {exc}"}), 500
