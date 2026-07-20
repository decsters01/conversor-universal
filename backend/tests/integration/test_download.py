"""Integration tests for download flow."""

import pytest
from pathlib import Path
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def input_folder(tmp_path):
    """Create input folder with files."""
    (tmp_path / "video.mp4").write_bytes(b"video content")
    (tmp_path / "audio.mp3").write_bytes(b"audio content")
    return tmp_path


@pytest.fixture
def output_folder(tmp_path):
    """Create output folder."""
    output = tmp_path / "output"
    output.mkdir()
    return output


class TestDownloadIntegration:
    """Integration tests for download flow."""

    def test_get_results_for_conversion(
        self, client: TestClient, input_folder: Path, output_folder: Path
    ):
        """Test getting results for a conversion."""
        # Create conversion
        payload = {
            "input_type": "folder",
            "folder_path": str(input_folder),
            "output_format": "full_text",
            "output_directory": str(output_folder),
        }

        create_response = client.post("/api/v1/conversions", json=payload)
        conversion_id = create_response.json()["id"]

        # Get results
        results_response = client.get(f"/api/v1/conversions/{conversion_id}/results")
        assert results_response.status_code == 200

        data = results_response.json()
        assert "total" in data
        assert "results" in data

    def test_results_pagination(
        self, client: TestClient, input_folder: Path, output_folder: Path
    ):
        """Test results pagination."""
        # Create conversion
        payload = {
            "input_type": "folder",
            "folder_path": str(input_folder),
            "output_format": "full_text",
            "output_directory": str(output_folder),
        }

        create_response = client.post("/api/v1/conversions", json=payload)
        conversion_id = create_response.json()["id"]

        # Get results with different pagination
        response1 = client.get(
            f"/api/v1/conversions/{conversion_id}/results",
            params={"limit": 1, "offset": 0}
        )
        response2 = client.get(
            f"/api/v1/conversions/{conversion_id}/results",
            params={"limit": 1, "offset": 1}
        )

        assert response1.status_code == 200
        assert response2.status_code == 200

    def test_download_nonexistent_result(self, client: TestClient):
        """Test downloading non-existent result."""
        from uuid import uuid4
        result_id = str(uuid4())

        response = client.get(f"/api/v1/results/{result_id}/download")
        assert response.status_code == 404

    def test_download_nonexistent_conversion(self, client: TestClient):
        """Test downloading non-existent conversion ZIP."""
        from uuid import uuid4
        conversion_id = str(uuid4())

        response = client.get(f"/api/v1/conversions/{conversion_id}/download")
        assert response.status_code == 404
