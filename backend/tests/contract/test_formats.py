"""Contract tests for GET /formats endpoint."""

import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


class TestGetFormatsContract:
    """Contract tests for GET /formats endpoint."""

    def test_get_formats_returns_200(self, client: TestClient):
        """Test that GET /formats returns 200 OK."""
        response = client.get("/api/v1/formats")
        assert response.status_code == 200

    def test_get_formats_returns_json(self, client: TestClient):
        """Test that GET /formats returns JSON."""
        response = client.get("/api/v1/formats")
        assert response.headers["content-type"] == "application/json"

    def test_get_formats_structure(self, client: TestClient):
        """Test that GET /formats returns correct structure."""
        response = client.get("/api/v1/formats")
        data = response.json()

        # Must have all category keys
        assert "video" in data
        assert "audio" in data
        assert "image" in data
        assert "pdf" in data

        # Each category must be a list
        assert isinstance(data["video"], list)
        assert isinstance(data["audio"], list)
        assert isinstance(data["image"], list)
        assert isinstance(data["pdf"], list)

    def test_get_formats_contains_common_extensions(self, client: TestClient):
        """Test that GET /formats contains common file extensions."""
        response = client.get("/api/v1/formats")
        data = response.json()

        # Video formats
        assert ".mp4" in data["video"]
        assert ".avi" in data["video"]
        assert ".mkv" in data["video"]

        # Audio formats
        assert ".mp3" in data["audio"]
        assert ".wav" in data["audio"]

        # Image formats
        assert ".jpg" in data["image"]
        assert ".png" in data["image"]

        # PDF
        assert ".pdf" in data["pdf"]

    def test_get_formats_extensions_start_with_dot(self, client: TestClient):
        """Test that all extensions start with a dot."""
        response = client.get("/api/v1/formats")
        data = response.json()

        for category, extensions in data.items():
            for ext in extensions:
                assert ext.startswith("."), f"Extension {ext} in {category} should start with dot"

    def test_get_formats_returns_sorted_lists(self, client: TestClient):
        """Test that format lists are sorted."""
        response = client.get("/api/v1/formats")
        data = response.json()

        for category, extensions in data.items():
            assert extensions == sorted(extensions), f"{category} extensions should be sorted"
