from flask import Blueprint, jsonify, request
from app.ai.integrity_service import register_ai_asset, verify_ai_asset
from app.ai.robustness_service import evaluate_model_robustness
ai_bp = Blueprint("ai_security", __name__)
def _is_safe_rel_path(path_str: str) -> bool:
    return bool(path_str) and ".." not in path_str and not path_str.startswith(("/", "\\"))
@ai_bp.route("/api/ai/register", methods=["POST"])
def register_asset_route():
    """Register a dataset or model file's SHA-256 baseline hash."""
    payload = request.get_json(silent=True) or {}
    asset_name = payload.get("asset_name", "").strip()
    asset_type = payload.get("asset_type", "").strip()
    relative_path = payload.get("relative_path", "").strip()
    if not asset_name or not _is_safe_rel_path(relative_path):
        return jsonify({"error": "Valid asset_name and safe relative_path are required"}), 400
    try:
        record = register_ai_asset(asset_name=asset_name, asset_type=asset_type, relative_path=relative_path)
        return jsonify({"status": "registered", "asset": record}), 200
    except (ValueError, FileNotFoundError) as exc:
        return jsonify({"error": str(exc)}), 400
@ai_bp.route("/api/ai/verify", methods=["POST"])
def verify_asset_route():
    """Verify an AI asset against its registered SHA-256 hash."""
    payload = request.get_json(silent=True) or {}
    asset_name = payload.get("asset_name", "").strip()
    if not asset_name:
        return jsonify({"error": "asset_name is required"}), 400
    try:
        result = verify_ai_asset(asset_name=asset_name)
        status_code = 200 if result["integrity_passed"] else 409
        return jsonify(result), status_code
    except KeyError as exc:
        return jsonify({"error": str(exc)}), 404
@ai_bp.route("/api/ai/robustness", methods=["POST"])
def robustness_route():
    """Run perturbation robustness evaluation on a dataset and model."""
    payload = request.get_json(silent=True) or {}
    dataset_path = payload.get("dataset_path", "ai_assets/datasets/network_traffic_sample.csv")
    model_path = payload.get("model_path", "ai_assets/models/intrusion_detector.joblib")
    if not _is_safe_rel_path(dataset_path) or not _is_safe_rel_path(model_path):
        return jsonify({"error": "Invalid dataset_path or model_path"}), 400
    try:
        report = evaluate_model_robustness(dataset_rel_path=dataset_path, model_rel_path=model_path)
        return jsonify({"status": "completed", "report": report}), 200
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc)}), 404
