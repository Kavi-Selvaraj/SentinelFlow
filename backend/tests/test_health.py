import sys
from pathlib import Path
import pytest
# Ensure backend/ is importable by pytest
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
def test_health_endpoint_returns_200(client):
    """Verify /api/health returns 200 OK and expected service metadata."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "healthy"
    assert data["service"] == "SentinelFlow"
    assert "timestamp_utc" in data
    assert data["modules"]["core_api"] == "active"
