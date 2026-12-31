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
def test_infra_scan_detects_container_misconfigs(client):
    """Verify Trivy and Checkov detect seeded Dockerfile/Compose issues in sample_app."""
    response = client.post("/api/scans/infra", json={"target_dir": "sample_app"})
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "completed"
    counts = data["summary"]["counts"]
    assert counts["containers_trivy"] >= 3
    assert counts["infrastructure_checkov"] >= 2
    assert (BASE_DIR / "reports" / "raw" / "trivy_report.json").exists()
    assert (BASE_DIR / "reports" / "raw" / "checkov_report.json").exists()
    assert (BASE_DIR / "reports" / "raw" / "infra_security_summary.json").exists()
