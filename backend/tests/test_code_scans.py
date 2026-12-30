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
def test_path_traversal_rejected(client):
    """Ensure API blocks path traversal attempts in target_dir."""
    response = client.post("/api/scans/code", json={"target_dir": "../outside"})
    assert response.status_code == 400
def test_code_security_suite_detects_seeded_flaws(client):
    """Verify Semgrep, Gitleaks, and pip-audit detect seeded vulnerabilities in sample_app."""
    response = client.post("/api/scans/code", json={"target_dir": "sample_app"})
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "completed"
    counts = data["summary"]["counts"]
    assert counts["sast_semgrep"] >= 3
    assert counts["secrets_gitleaks"] >= 1
    assert counts["dependencies_pip_audit"] >= 1
    # Confirm raw JSON report files were generated
    assert (BASE_DIR / "reports" / "raw" / "semgrep_report.json").exists()
    assert (BASE_DIR / "reports" / "raw" / "gitleaks_report.json").exists()
    assert (BASE_DIR / "reports" / "raw" / "pip_audit_report.json").exists()
    assert (BASE_DIR / "reports" / "raw" / "code_security_summary.json").exists()
