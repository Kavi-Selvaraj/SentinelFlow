import shutil
import sys
from pathlib import Path
import pytest
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
from app import create_app
from app.config.settings import BASE_DIR
@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client
def test_ai_asset_tamper_detection(client):
    """Verify SHA-256 registry passes clean assets and flags tampered datasets."""
    src_csv = BASE_DIR / "ai_assets" / "datasets" / "network_traffic_sample.csv"
    temp_csv = BASE_DIR / "ai_assets" / "datasets" / "_temp_test_dataset.csv"
    shutil.copyfile(src_csv, temp_csv)
    try:
        # 1. Register temporary dataset
        reg_resp = client.post("/api/ai/register", json={
            "asset_name": "temp_test_dataset",
            "asset_type": "dataset",
            "relative_path": "ai_assets/datasets/_temp_test_dataset.csv"
        })
        assert reg_resp.status_code == 200
        # 2. Verify unmodified asset -> 200 VERIFIED
        ok_resp = client.post("/api/ai/verify", json={"asset_name": "temp_test_dataset"})
        assert ok_resp.status_code == 200
        assert ok_resp.get_json()["status"] == "VERIFIED"
        # 3. Simulate data poisoning by appending 1 tampered row
        with temp_csv.open("a", encoding="utf-8") as f:
            f.write("0.1,0.2,0.3,0.4,0.5,0.6,0\n")
        # 4. Verify tampered asset -> 409 TAMPERED
        tamper_resp = client.post("/api/ai/verify", json={"asset_name": "temp_test_dataset"})
        assert tamper_resp.status_code == 409
        tamper_data = tamper_resp.get_json()
        assert tamper_data["status"] == "TAMPERED"
        assert tamper_data["integrity_passed"] is False
    finally:
        if temp_csv.exists():
            temp_csv.unlink()
def test_ai_robustness_evaluation(client):
    """Verify perturbation robustness evaluation runs and returns accuracy metrics."""
    resp = client.post("/api/ai/robustness", json={})
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["status"] == "completed"
    report = data["report"]
    assert 0.5 <= report["clean_accuracy"] <= 1.0
    assert len(report["evaluations"]) == 3
