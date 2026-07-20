"""Integration tests for WebSocket progress."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


class TestWebSocketProgress:
    """Integration tests for WebSocket progress."""

    def test_websocket_endpoint_exists(self, client: TestClient):
        """WS is mounted at /ws/conversions/{id} (not under /api/v1)."""
        conversion_id = uuid4()
        with client.websocket_connect(f"/ws/conversions/{conversion_id}") as websocket:
            assert websocket is not None

    def test_websocket_not_under_api_v1(self, client: TestClient):
        """Legacy misaligned path under /api/v1 must not be the WS route."""
        conversion_id = uuid4()
        with pytest.raises(Exception):
            with client.websocket_connect(
                f"/api/v1/ws/conversions/{conversion_id}"
            ):
                pass

    def test_websocket_can_send_commands(self, client: TestClient):
        """Client can send pause/resume/cancel over the WS channel."""
        conversion_id = uuid4()
        with client.websocket_connect(f"/ws/conversions/{conversion_id}") as websocket:
            websocket.send_text("pause")
            websocket.send_text("resume")
            websocket.send_text("cancel")
            # cancel without an existing job returns an error payload
            msg = websocket.receive_json()
            assert msg["type"] == "error"
            assert "not found" in msg["error"].lower()
