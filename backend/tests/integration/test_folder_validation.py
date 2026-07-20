"""Integration tests for folder validation flow."""

import pytest
from pathlib import Path
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def folder_with_mixed_files(tmp_path):
    """Create folder with mixed file types."""
    # Videos
    (tmp_path / "video1.mp4").write_bytes(b"video content 1")
    (tmp_path / "video2.avi").write_bytes(b"video content 2")

    # Audios
    (tmp_path / "audio1.mp3").write_bytes(b"audio content 1")
    (tmp_path / "audio2.wav").write_bytes(b"audio content 2")

    # Images
    (tmp_path / "image1.jpg").write_bytes(b"image content 1")
    (tmp_path / "image2.png").write_bytes(b"image content 2")

    # PDFs
    (tmp_path / "doc1.pdf").write_bytes(b"pdf content 1")

    # Unsupported
    (tmp_path / "notes.txt").write_bytes(b"text content")
    (tmp_path / "data.csv").write_bytes(b"csv content")

    return tmp_path


@pytest.fixture
def empty_folder(tmp_path):
    """Create empty folder."""
    empty = tmp_path / "empty"
    empty.mkdir()
    return empty


@pytest.fixture
def folder_with_subfolders(tmp_path):
    """Create folder with subfolders."""
    # Create subfolders
    videos = tmp_path / "videos"
    videos.mkdir()
    (videos / "video.mp4").write_bytes(b"video")

    audio = tmp_path / "audio"
    audio.mkdir()
    (audio / "audio.mp3").write_bytes(b"audio")

    return tmp_path


class TestFolderValidationIntegration:
    """Integration tests for folder validation flow."""

    def test_validate_folder_with_mixed_files(
        self, client: TestClient, folder_with_mixed_files: Path
    ):
        """Test validating folder with mixed file types."""
        response = client.post(
            "/api/v1/folders/validate",
            params={"folder_path": str(folder_with_mixed_files)}
        )

        assert response.status_code == 200
        data = response.json()

        assert data["valid"] is True
        assert data["total_files"] == 7  # Excluding .txt and .csv
        assert data["supported_files"] == 7

        # Check file types
        assert data["files_by_type"]["video"] == 2
        assert data["files_by_type"]["audio"] == 2
        assert data["files_by_type"]["image"] == 2
        assert data["files_by_type"]["pdf"] == 1

    def test_validate_empty_folder(
        self, client: TestClient, empty_folder: Path
    ):
        """Test validating empty folder."""
        response = client.post(
            "/api/v1/folders/validate",
            params={"folder_path": str(empty_folder)}
        )

        assert response.status_code == 200
        data = response.json()

        assert data["valid"] is False
        assert data["total_files"] == 0
        assert len(data["errors"]) > 0

    def test_validate_nonexistent_folder(self, client: TestClient):
        """Test validating non-existent folder."""
        response = client.post(
            "/api/v1/folders/validate",
            params={"folder_path": "/nonexistent/path"}
        )

        assert response.status_code == 400

    def test_validate_folder_with_subfolders(
        self, client: TestClient, folder_with_subfolders: Path
    ):
        """Test validating folder with subfolders (recursive)."""
        response = client.post(
            "/api/v1/folders/validate",
            params={"folder_path": str(folder_with_subfolders)}
        )

        assert response.status_code == 200
        data = response.json()

        assert data["valid"] is True
        assert data["total_files"] == 2

    def test_validate_folder_returns_correct_structure(
        self, client: TestClient, folder_with_mixed_files: Path
    ):
        """Test that response has correct structure."""
        response = client.post(
            "/api/v1/folders/validate",
            params={"folder_path": str(folder_with_mixed_files)}
        )

        data = response.json()

        # Required fields
        assert "valid" in data
        assert "total_files" in data
        assert "supported_files" in data
        assert "files_by_type" in data
        assert "errors" in data

        # Types
        assert isinstance(data["valid"], bool)
        assert isinstance(data["total_files"], int)
        assert isinstance(data["supported_files"], int)
        assert isinstance(data["files_by_type"], dict)
        assert isinstance(data["errors"], list)

    def test_validate_folder_then_create_conversion(
        self, client: TestClient, folder_with_mixed_files: Path
    ):
        """Test full flow: validate folder then create conversion."""
        # Step 1: Validate folder
        validate_response = client.post(
            "/api/v1/folders/validate",
            params={"folder_path": str(folder_with_mixed_files)}
        )

        assert validate_response.status_code == 200
        validate_data = validate_response.json()

        assert validate_data["valid"] is True

        # Step 2: Create conversion
        conversion_payload = {
            "input_type": "folder",
            "folder_path": str(folder_with_mixed_files),
            "output_format": "full_text",
            "output_directory": str(folder_with_mixed_files / "output"),
        }

        conversion_response = client.post(
            "/api/v1/conversions",
            json=conversion_payload
        )

        assert conversion_response.status_code == 201
        conversion_data = conversion_response.json()

        assert conversion_data["input_type"] == "folder"
        assert conversion_data["status"] == "pending"
