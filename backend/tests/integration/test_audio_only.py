"""Integration tests for audio-only conversion."""

import pytest
from pathlib import Path
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def input_folder_with_videos(tmp_path):
    """Create folder with video files."""
    (tmp_path / "video1.mp4").write_bytes(b"video content 1")
    (tmp_path / "video2.avi").write_bytes(b"video content 2")
    return tmp_path


@pytest.fixture
def output_folder(tmp_path):
    """Create output folder."""
    output = tmp_path / "output"
    output.mkdir()
    return output


class TestAudioOnlyConversion:
    """Integration tests for audio-only conversion."""

    def test_create_audio_only_conversion(
        self, client: TestClient, input_folder_with_videos: Path, output_folder: Path
    ):
        """Test creating audio-only conversion."""
        payload = {
            "input_type": "folder",
            "folder_path": str(input_folder_with_videos),
            "output_format": "audio_only",
            "output_directory": str(output_folder),
        }

        response = client.post("/api/v1/conversions", json=payload)

        assert response.status_code == 201
        data = response.json()

        assert data["output_format"] == "audio_only"
        assert data["status"] == "pending"

    def test_audio_only_conversion_with_files(
        self, client: TestClient, input_folder_with_videos: Path, output_folder: Path
    ):
        """Test audio-only conversion with selected files."""
        files = [
            str(input_folder_with_videos / "video1.mp4"),
            str(input_folder_with_videos / "video2.avi"),
        ]

        payload = {
            "input_type": "files",
            "selected_files": files,
            "output_format": "audio_only",
            "output_directory": str(output_folder),
        }

        response = client.post("/api/v1/conversions", json=payload)

        assert response.status_code == 201
        data = response.json()

        assert data["output_format"] == "audio_only"

    def test_audio_only_conversion_details(
        self, client: TestClient, input_folder_with_videos: Path, output_folder: Path
    ):
        """Test that audio-only conversion has correct details."""
        payload = {
            "input_type": "folder",
            "folder_path": str(input_folder_with_videos),
            "output_format": "audio_only",
            "output_directory": str(output_folder),
        }

        # Create conversion
        create_response = client.post("/api/v1/conversions", json=payload)
        conversion_id = create_response.json()["id"]

        # Get conversion details
        get_response = client.get(f"/api/v1/conversions/{conversion_id}")
        data = get_response.json()

        assert data["output_format"] == "audio_only"
        assert data["total_files"] == 2
