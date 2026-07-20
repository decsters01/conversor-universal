"""Contract tests for POST /folders/validate endpoint."""

import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def valid_folder_path(tmp_path):
    """Create a valid folder with files for testing."""
    # Create test files
    (tmp_path / "video.mp4").write_bytes(b"video content")
    (tmp_path / "audio.mp3").write_bytes(b"audio content")
    (tmp_path / "image.jpg").write_bytes(b"image content")
    return str(tmp_path)


@pytest.fixture
def empty_folder_path(tmp_path):
    """Create an empty folder for testing."""
    empty = tmp_path / "empty"
    empty.mkdir()
    return str(empty)


@pytest.fixture
def non_existent_path():
    """Return a non-existent folder path."""
    return "/non/existent/path"


class TestValidateFolderContract:
    """Contract tests for POST /folders/validate endpoint."""

    def test_validate_folder_returns_200_for_valid_folder(
        self, client: TestClient, valid_folder_path: str
    ):
        """Test that valid folder returns 200."""
        response = client.post(
            "/api/v1/folders/validate",
            params={"folder_path": valid_folder_path}
        )
        assert response.status_code == 200

    def test_validate_folder_returns_400_for_non_existent(
        self, client: TestClient, non_existent_path: str
    ):
        """Test that non-existent folder returns 400."""
        response = client.post(
            "/api/v1/folders/validate",
            params={"folder_path": non_existent_path}
        )
        assert response.status_code == 400

    def test_validate_folder_returns_json(self, client: TestClient, valid_folder_path: str):
        """Test that response is JSON."""
        response = client.post(
            "/api/v1/folders/validate",
            params={"folder_path": valid_folder_path}
        )
        assert response.headers["content-type"] == "application/json"

    def test_validate_folder_structure(self, client: TestClient, valid_folder_path: str):
        """Test that response has correct structure."""
        response = client.post(
            "/api/v1/folders/validate",
            params={"folder_path": valid_folder_path}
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

    def test_validate_folder_with_files(self, client: TestClient, valid_folder_path: str):
        """Test validation of folder with files."""
        response = client.post(
            "/api/v1/folders/validate",
            params={"folder_path": valid_folder_path}
        )
        data = response.json()

        assert data["valid"] is True
        assert data["total_files"] == 3
        assert data["supported_files"] == 3
        assert data["files_by_type"]["video"] == 1
        assert data["files_by_type"]["audio"] == 1
        assert data["files_by_type"]["image"] == 1

    def test_validate_empty_folder(self, client: TestClient, empty_folder_path: str):
        """Test validation of empty folder."""
        response = client.post(
            "/api/v1/folders/validate",
            params={"folder_path": empty_folder_path}
        )
        data = response.json()

        assert data["valid"] is False
        assert data["total_files"] == 0
        assert len(data["errors"]) > 0

    def test_validate_folder_error_message(self, client: TestClient, non_existent_path: str):
        """Test that error response has message."""
        response = client.post(
            "/api/v1/folders/validate",
            params={"folder_path": non_existent_path}
        )
        data = response.json()

        assert "detail" in data
