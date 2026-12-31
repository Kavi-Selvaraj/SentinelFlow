from flask import Blueprint, jsonify, request
from app.services.code_scan_service import execute_code_security_suite
from app.services.infra_scan_service import execute_infra_security_suite
scans_bp = Blueprint("scans", __name__)
def _is_safe_target(target_dir: str) -> bool:
    return bool(target_dir) and ".." not in target_dir and not target_dir.startswith(("/", "\\"))
@scans_bp.route("/api/scans/code", methods=["POST"])
def trigger_code_scan():
    """Trigger SAST, secret detection, and dependency scans on a target directory."""
    payload = request.get_json(silent=True) or {}
    target_dir = payload.get("target_dir", "sample_app")
    if not _is_safe_target(target_dir):
        return jsonify({"error": "Invalid target_dir path"}), 400
    try:
        summary = execute_code_security_suite(target_dir=target_dir)
        return jsonify({"status": "completed", "summary": summary}), 200
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc)}), 404
    except Exception as exc:
        return jsonify({"error": f"Scan execution failed: {exc}"}), 500
@scans_bp.route("/api/scans/infra", methods=["POST"])
def trigger_infra_scan():
    """Trigger Trivy container config and Checkov IaC scans on a target directory."""
    payload = request.get_json(silent=True) or {}
    target_dir = payload.get("target_dir", "sample_app")
    if not _is_safe_target(target_dir):
        return jsonify({"error": "Invalid target_dir path"}), 400
    try:
        summary = execute_infra_security_suite(target_dir=target_dir)
        return jsonify({"status": "completed", "summary": summary}), 200
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc)}), 404
    except Exception as exc:
        return jsonify({"error": f"Infrastructure scan failed: {exc}"}), 500
