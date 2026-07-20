"""Contract tests for download endpoints."""

import pytest
from pathlib import Path
from fastapi.testclient import TestClient
from uuid import uuid4

from src.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


class TestDownloadContract:
    """Contract tests for download endpoints."""

    def test_download_result_returns_404_for_nonexistent(self, client: TestClient):
        """Test that downloading non-existent result returns 404."""
        result_id = str(uuid4())
        response = client.get(f"/api/v1/results/{result_id}/download")
        assert response.status_code == 404

    def test_download_all_returns_404_for_nonexistent(self, client: TestClient):
        """Test that downloading non-existent conversion returns 404."""
        conversion_id = str(uuid4())
        response = client.get(f"/api/v1/conversions/{conversion_id}/download")
        assert response.status_code == 404

    def test_get_results_returns_404_for_nonexistent(self, client: TestClient):
        """Test that getting results for non-existent conversion returns 404."""
        conversion_id = str(uuid4())
        response = client.get(f"/api/v1/conversions/{conversion_id}/results")
        assert response.status_code == 404

    def test_get_results_returns_valid_structure(self, client: TestClient):
        """Test that getting results returns valid structure."""
        # First create a conversion
        payload = {
            "input_type": "folder",
            "folder_path": "/path/to/input",
            "output_format": "full_text",
            "output_directory": "/path/to/output",
        }

        create_response = client.post("/api/v1/conversions", json=payload)
        conversion_id = create_response.json()["id"]

        # Get results
        response = client.get(f"/api/v1/conversions/{conversion_id}/results")
        assert response.status_code == 200

        data = response.json()
        assert "total" in data
        assert "limit" in data
        assert "offset" in data
        assert "results" in data
        assert isinstance(data["results"], list)

    def test_get_results_supports_pagination(self, client: TestClient):
        """Test that results endpoint supports pagination."""
        # Create a conversion
        payload = {
            "input_type": "folder",
            "folder_path": "/path/to/input",
            "output_format": "full_text",
            "output_directory": "/path/to/output",
        }

        create_response = client.post("/api/v1/conversions", json=payload)
        conversion_id = create_response.json()["id"]

        # Get results with pagination
        response = client.get(
            f"/api/v1/conversions/{conversion_id}/results",
            params={"limit": 10, "offset": 0}
        )
        assert response.status_code == 200

        data = response.json()
        assert data["limit"] == 10
        assert data["offset"] == 0
