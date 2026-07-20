"""Integration tests for conversion flow."""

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
    (tmp_path / "image.jpg").write_bytes(b"image content")
    (tmp_path / "document.pdf").write_bytes(b"pdf content")
    return tmp_path


@pytest.fixture
def output_folder(tmp_path):
    """Create output folder."""
    output = tmp_path / "output"
    output.mkdir()
    return output


class TestConversionFlowIntegration:
    """Integration tests for conversion flow."""

    def test_create_conversion_with_folder(
        self, client: TestClient, input_folder: Path, output_folder: Path
    ):
        """Test creating conversion with folder input."""
        payload = {
            "input_type": "folder",
            "folder_path": str(input_folder),
            "output_format": "full_text",
            "output_directory": str(output_folder),
        }

        response = client.post("/api/v1/conversions", json=payload)

        assert response.status_code == 201
        data = response.json()

        assert data["input_type"] == "folder"
        assert data["folder_path"] == str(input_folder)
        assert data["output_format"] == "full_text"
        assert data["output_directory"] == str(output_folder)
        assert data["status"] == "pending"
        assert data["progress"] == 0.0
        assert data["total_files"] > 0

    def test_create_conversion_with_files(
        self, client: TestClient, input_folder: Path, output_folder: Path
    ):
        """Test creating conversion with selected files."""
        files = [
            str(input_folder / "video.mp4"),
            str(input_folder / "audio.mp3"),
        ]

        payload = {
            "input_type": "files",
            "selected_files": files,
            "output_format": "full_text",
            "output_directory": str(output_folder),
        }

        response = client.post("/api/v1/conversions", json=payload)

        assert response.status_code == 201
        data = response.json()

        assert data["input_type"] == "files"
        assert data["status"] == "pending"

    def test_create_and_get_conversion(
        self, client: TestClient, input_folder: Path, output_folder: Path
    ):
        """Test creating and retrieving a conversion."""
        # Create conversion
        create_payload = {
            "input_type": "folder",
            "folder_path": str(input_folder),
            "output_format": "full_text",
            "output_directory": str(output_folder),
        }

        create_response = client.post("/api/v1/conversions", json=create_payload)
        assert create_response.status_code == 201

        conversion_id = create_response.json()["id"]

        # Get conversion
        get_response = client.get(f"/api/v1/conversions/{conversion_id}")
        assert get_response.status_code == 200

        get_data = get_response.json()
        assert get_data["id"] == conversion_id

    def test_list_conversions(
        self, client: TestClient, input_folder: Path, output_folder: Path
    ):
        """Test listing conversions."""
        # Create multiple conversions
        for i in range(3):
            payload = {
                "input_type": "folder",
                "folder_path": str(input_folder),
                "output_format": "full_text",
                "output_directory": str(output_folder),
            }
            client.post("/api/v1/conversions", json=payload)

        # List conversions
        response = client.get("/api/v1/conversions")

        assert response.status_code == 200
        data = response.json()

        assert data["total"] >= 3
        assert len(data["conversions"]) >= 3

    def test_cancel_conversion(
        self, client: TestClient, input_folder: Path, output_folder: Path
    ):
        """Test cancelling a conversion."""
        # Create conversion
        create_payload = {
            "input_type": "folder",
            "folder_path": str(input_folder),
            "output_format": "full_text",
            "output_directory": str(output_folder),
        }

        create_response = client.post("/api/v1/conversions", json=create_payload)
        conversion_id = create_response.json()["id"]

        # Cancel conversion
        cancel_response = client.post(f"/api/v1/conversions/{conversion_id}/cancel")
        assert cancel_response.status_code == 200

        # Verify cancellation
        get_response = client.get(f"/api/v1/conversions/{conversion_id}")
        assert get_response.json()["status"] == "cancelled"

    def test_create_conversion_with_different_formats(
        self, client: TestClient, input_folder: Path, output_folder: Path
    ):
        """Test creating conversion with different output formats."""
        formats = [
            "full_text",
            "audio_only",
            "ocr_only",
            "pdf_text",
            "video_to_text",
            "image_to_text",
            "audio_to_text",
        ]

        for output_format in formats:
            payload = {
                "input_type": "folder",
                "folder_path": str(input_folder),
                "output_format": output_format,
                "output_directory": str(output_folder),
            }

            response = client.post("/api/v1/conversions", json=payload)
            assert response.status_code == 201

            data = response.json()
            assert data["output_format"] == output_format

    def test_get_nonexistent_conversion(self, client: TestClient):
        """Test getting a non-existent conversion."""
        response = client.get("/api/v1/conversions/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404

    def test_cancel_nonexistent_conversion(self, client: TestClient):
        """Test cancelling a non-existent conversion."""
        response = client.post(
            "/api/v1/conversions/00000000-0000-0000-0000-000000000000/cancel"
        )
        assert response.status_code == 404
