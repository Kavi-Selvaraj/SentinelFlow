import sys
from pathlib import Path
import pytest
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
from app import create_app
@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client
def test_risk_evaluation_and_policy_gate(client):
    """Verify risk scoring produces explainable scores and blocks unsafe sample_app."""
    resp = client.post("/api/risk/evaluate")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["status"] == "evaluated"
    gate = data["policy_gate"]
    assert gate["gate_decision"] == "BLOCK"
    assert gate["overall_risk_score"] > 70.0
    assert gate["violation_count"] >= 1
    # Verify findings include explainable score breakdown
    findings_resp = client.get("/api/risk/findings")
    assert findings_resp.status_code == 200
    findings = findings_resp.get_json()["findings"]
    assert len(findings) >= 5
    top_finding = findings[0]
    assert "score_explanation" in top_finding
    assert "rationale" in top_finding["score_explanation"]
def test_remediation_approval_workflow(client):
    """Verify human-in-the-loop remediation approval and MTTR duration tracking."""
    queue_resp = client.get("/api/remediation")
    assert queue_resp.status_code == 200
    items = queue_resp.get_json()["items"]
    assert len(items) >= 1
    target_id = items[0]["finding_id"]
    # Approve remediation
    approve_resp = client.post(
        f"/api/remediation/{target_id}/decision",
        json={"decision": "APPROVED", "reviewer": "kavi-sec-lead"}
    )
    assert approve_resp.status_code == 200
    assert approve_resp.get_json()["item"]["status"] == "APPROVED"
    # Mark applied and confirm MTTR metric recorded
    apply_resp = client.post(
        f"/api/remediation/{target_id}/decision",
        json={"decision": "APPLIED", "reviewer": "kavi-sec-lead"}
    )
    assert apply_resp.status_code == 200
    applied_item = apply_resp.get_json()["item"]
    assert applied_item["status"] == "APPLIED"
    assert "remediation_duration_sec" in applied_item
