import json
from flask import Blueprint, jsonify, request
from app.config.settings import BASE_DIR
from app.security.policy_engine import evaluate_security_gate
from app.security.remediation_service import decide_remediation, sync_remediation_queue
risk_bp = Blueprint("risk", __name__)
SCORED_REPORT_PATH = BASE_DIR / "reports" / "normalized" / "scored_findings.json"
@risk_bp.route("/api/risk/evaluate", methods=["POST"])
def run_risk_and_policy_evaluation():
    """Normalize raw scanner outputs, compute risk scores, and evaluate CI/CD policy gate."""
    try:
        decision = evaluate_security_gate()
        queue_summary = sync_remediation_queue()
        return jsonify({
            "status": "evaluated",
            "policy_gate": decision,
            "remediation_summary": {
                "total_items": queue_summary["total_items"],
                "pending_approval": queue_summary["pending_approval"]
            }
        }), 200
    except Exception as exc:
        return jsonify({"error": f"Risk evaluation failed: {exc}"}), 500
@risk_bp.route("/api/risk/findings", methods=["GET"])
def get_scored_findings():
    """Return ranked, explainable risk-scored findings."""
    if not SCORED_REPORT_PATH.exists():
        evaluate_security_gate()
    report = json.loads(SCORED_REPORT_PATH.read_text(encoding="utf-8"))
    return jsonify(report), 200
@risk_bp.route("/api/remediation", methods=["GET"])
def list_remediation_queue():
    """List all prioritized remediation items and approval states."""
    summary = sync_remediation_queue()
    return jsonify(summary), 200
@risk_bp.route("/api/remediation/<finding_id>/decision", methods=["POST"])
def update_remediation_status(finding_id: str):
    """Approve, apply, or reject a specific remediation recommendation."""
    payload = request.get_json(silent=True) or {}
    decision = payload.get("decision", "")
    reviewer = payload.get("reviewer", "security-lead")
    try:
        updated = decide_remediation(finding_id=finding_id, decision=decision, reviewer=reviewer)
        return jsonify({"status": "updated", "item": updated}), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except KeyError as exc:
        return jsonify({"error": str(exc)}), 404
