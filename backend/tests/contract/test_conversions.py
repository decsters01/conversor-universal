"""Contract tests for POST /conversions endpoint."""

import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def valid_conversion_payload():
    """Create a valid conversion payload."""
    return {
        "input_type": "folder",
        "folder_path": "/path/to/input",
        "output_format": "full_text",
        "output_directory": "/path/to/output",
    }


@pytest.fixture
def valid_files_conversion_payload():
    """Create a valid files conversion payload."""
    return {
        "input_type": "files",
        "selected_files": ["/path/to/file1.mp4", "/path/to/file2.mp3"],
        "output_format": "full_text",
        "output_directory": "/path/to/output",
    }


class TestCreateConversionContract:
    """Contract tests for POST /conversions endpoint."""

    def test_create_conversion_returns_201(
        self, client: TestClient, valid_conversion_payload: dict
    ):
        """Test that POST /conversions returns 201 Created."""
        response = client.post("/api/v1/conversions", json=valid_conversion_payload)
        assert response.status_code == 201

    def test_create_conversion_returns_json(
        self, client: TestClient, valid_conversion_payload: dict
    ):
        """Test that response is JSON."""
        response = client.post("/api/v1/conversions", json=valid_conversion_payload)
        assert response.headers["content-type"] == "application/json"

    def test_create_conversion_structure(
        self, client: TestClient, valid_conversion_payload: dict
    ):
        """Test that response has correct structure."""
        response = client.post("/api/v1/conversions", json=valid_conversion_payload)
        data = response.json()

        # Required fields
        assert "id" in data
        assert "input_type" in data
        assert "output_format" in data
        assert "output_directory" in data
        assert "status" in data
        assert "progress" in data
        assert "total_files" in data
        assert "processed_files" in data
        assert "successful_files" in data
        assert "failed_files" in data
        assert "created_at" in data

    def test_create_conversion_with_folder(
        self, client: TestClient, valid_conversion_payload: dict
    ):
        """Test creating conversion with folder input."""
        response = client.post("/api/v1/conversions", json=valid_conversion_payload)
        data = response.json()

        assert data["input_type"] == "folder"
        assert data["folder_path"] == "/path/to/input"
        assert data["output_format"] == "full_text"
        assert data["output_directory"] == "/path/to/output"
        assert data["status"] == "pending"
        assert data["progress"] == 0.0

    def test_create_conversion_with_files(
        self, client: TestClient, valid_files_conversion_payload: dict
    ):
        """Test creating conversion with files input."""
        response = client.post("/api/v1/conversions", json=valid_files_conversion_payload)
        data = response.json()

        assert data["input_type"] == "files"
        assert data["output_format"] == "full_text"

    def test_create_conversion_invalid_input_type(self, client: TestClient):
        """Test that invalid input_type returns 400."""
        payload = {
            "input_type": "invalid",
            "output_format": "full_text",
            "output_directory": "/path/to/output",
        }
        response = client.post("/api/v1/conversions", json=payload)
        assert response.status_code == 400

    def test_create_conversion_missing_folder_path(self, client: TestClient):
        """Test that missing folder_path for folder type returns 400."""
        payload = {
            "input_type": "folder",
            "output_format": "full_text",
            "output_directory": "/path/to/output",
        }
        response = client.post("/api/v1/conversions", json=payload)
        assert response.status_code == 400

    def test_create_conversion_missing_selected_files(self, client: TestClient):
        """Test that missing selected_files for files type returns 400."""
        payload = {
            "input_type": "files",
            "output_format": "full_text",
            "output_directory": "/path/to/output",
        }
        response = client.post("/api/v1/conversions", json=payload)
        assert response.status_code == 400

    def test_create_conversion_invalid_output_format(self, client: TestClient):
        """Test that invalid output_format returns 400."""
        payload = {
            "input_type": "folder",
            "folder_path": "/path/to/input",
            "output_format": "invalid_format",
            "output_directory": "/path/to/output",
        }
        response = client.post("/api/v1/conversions", json=payload)
        assert response.status_code == 422  # Validation error

    def test_create_conversion_returns_uuid(self, client: TestClient, valid_conversion_payload: dict):
        """Test that returned ID is a valid UUID."""
        import re
        response = client.post("/api/v1/conversions", json=valid_conversion_payload)
        data = response.json()

        uuid_pattern = re.compile(
            r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',
            re.IGNORECASE
        )
        assert uuid_pattern.match(data["id"])
