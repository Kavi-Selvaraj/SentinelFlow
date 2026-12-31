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
def test_full_pipeline_persists_to_sqlite_and_computes_metrics(client):
    """Verify full end-to-end pipeline persists to SQLite and populates evaluation metrics."""
    run_resp = client.post("/api/pipeline/run", json={"target_dir": "sample_app"})
    assert run_resp.status_code == 200
    run_data = run_resp.get_json()
    assert run_data["status"] == "completed"
    assert run_data["run_id"] >= 1
    assert run_data["policy_gate"]["gate_decision"] == "BLOCK"
    assert run_data["ai_security"]["dataset_status"] == "VERIFIED"
    assert run_data["ai_security"]["model_status"] == "VERIFIED"
    # Check SQLite history endpoint
    hist_resp = client.get("/api/pipeline/history")
    assert hist_resp.status_code == 200
    runs = hist_resp.get_json()["runs"]
    assert len(runs) >= 1
    assert runs[0]["id"] == run_data["run_id"]
    # Check empirical evaluation metrics endpoint
    metrics_resp = client.get("/api/metrics/evaluation")
    assert metrics_resp.status_code == 200
    metrics = metrics_resp.get_json()["metrics"]
    assert metrics["seeded_domain_detection_rate_pct"] == 100.0
    assert metrics["risk_prioritization_spread"]["prioritization_delta"] > 0
