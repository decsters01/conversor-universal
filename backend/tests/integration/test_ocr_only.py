"""Integration tests for OCR-only conversion."""

import pytest
from pathlib import Path
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def input_folder_with_images(tmp_path):
    """Create folder with image files."""
    (tmp_path / "image1.jpg").write_bytes(b"image content 1")
    (tmp_path / "image2.png").write_bytes(b"image content 2")
    (tmp_path / "image3.bmp").write_bytes(b"image content 3")
    return tmp_path


@pytest.fixture
def output_folder(tmp_path):
    """Create output folder."""
    output = tmp_path / "output"
    output.mkdir()
    return output


class TestOcrOnlyConversion:
    """Integration tests for OCR-only conversion."""

    def test_create_ocr_only_conversion(
        self, client: TestClient, input_folder_with_images: Path, output_folder: Path
    ):
        """Test creating OCR-only conversion."""
        payload = {
            "input_type": "folder",
            "folder_path": str(input_folder_with_images),
            "output_format": "ocr_only",
            "output_directory": str(output_folder),
        }

        response = client.post("/api/v1/conversions", json=payload)

        assert response.status_code == 201
        data = response.json()

        assert data["output_format"] == "ocr_only"
        assert data["status"] == "pending"

    def test_ocr_only_conversion_with_files(
        self, client: TestClient, input_folder_with_images: Path, output_folder: Path
    ):
        """Test OCR-only conversion with selected files."""
        files = [
            str(input_folder_with_images / "image1.jpg"),
            str(input_folder_with_images / "image2.png"),
        ]

        payload = {
            "input_type": "files",
            "selected_files": files,
            "output_format": "ocr_only",
            "output_directory": str(output_folder),
        }

        response = client.post("/api/v1/conversions", json=payload)

        assert response.status_code == 201
        data = response.json()

        assert data["output_format"] == "ocr_only"

    def test_ocr_only_conversion_details(
        self, client: TestClient, input_folder_with_images: Path, output_folder: Path
    ):
        """Test that OCR-only conversion has correct details."""
        payload = {
            "input_type": "folder",
            "folder_path": str(input_folder_with_images),
            "output_format": "ocr_only",
            "output_directory": str(output_folder),
        }

        # Create conversion
        create_response = client.post("/api/v1/conversions", json=payload)
        conversion_id = create_response.json()["id"]

        # Get conversion details
        get_response = client.get(f"/api/v1/conversions/{conversion_id}")
        data = get_response.json()

        assert data["output_format"] == "ocr_only"
        assert data["total_files"] == 3
