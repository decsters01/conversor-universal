"""Unit tests for ProgressService."""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from src.services.progress_service import ProgressService


@pytest.fixture
def progress_service():
    """Create ProgressService instance."""
    return ProgressService()


@pytest.fixture
def mock_websocket():
    """Create mock WebSocket."""
    ws = MagicMock()
    ws.send_json = AsyncMock()
    return ws


class TestProgressService:
    """Tests for ProgressService."""

    @pytest.mark.asyncio
    async def test_register_client(
        self, progress_service: ProgressService, mock_websocket: MagicMock
    ):
        """Test registering a WebSocket client."""
        conversion_id = uuid4()

        await progress_service.register_client(conversion_id, mock_websocket)

        assert progress_service.get_client_count(conversion_id) == 1

    @pytest.mark.asyncio
    async def test_unregister_client(
        self, progress_service: ProgressService, mock_websocket: MagicMock
    ):
        """Test unregistering a WebSocket client."""
        conversion_id = uuid4()

        await progress_service.register_client(conversion_id, mock_websocket)
        assert progress_service.get_client_count(conversion_id) == 1

        await progress_service.unregister_client(conversion_id, mock_websocket)
        assert progress_service.get_client_count(conversion_id) == 0

    @pytest.mark.asyncio
    async def test_send_progress(
        self, progress_service: ProgressService, mock_websocket: MagicMock
    ):
        """Test sending progress update."""
        conversion_id = uuid4()

        await progress_service.register_client(conversion_id, mock_websocket)
        await progress_service.send_progress(
            conversion_id,
            progress=0.5,
            status="running",
            message="Processing file 1 of 2"
        )

        mock_websocket.send_json.assert_called_once()
        call_args = mock_websocket.send_json.call_args[0][0]
        assert call_args["type"] == "progress"
        assert call_args["progress"] == 0.5
        assert call_args["status"] == "running"

    @pytest.mark.asyncio
    async def test_send_status(
        self, progress_service: ProgressService, mock_websocket: MagicMock
    ):
        """Test sending status update."""
        conversion_id = uuid4()

        await progress_service.register_client(conversion_id, mock_websocket)
        await progress_service.send_status(
            conversion_id,
            status="completed",
            message="Conversion complete"
        )

        mock_websocket.send_json.assert_called_once()
        call_args = mock_websocket.send_json.call_args[0][0]
        assert call_args["type"] == "status"
        assert call_args["status"] == "completed"

    @pytest.mark.asyncio
    async def test_send_error(
        self, progress_service: ProgressService, mock_websocket: MagicMock
    ):
        """Test sending error update."""
        conversion_id = uuid4()

        await progress_service.register_client(conversion_id, mock_websocket)
        await progress_service.send_error(
            conversion_id,
            error="Conversion failed",
            file_name="video.mp4"
        )

        mock_websocket.send_json.assert_called_once()
        call_args = mock_websocket.send_json.call_args[0][0]
        assert call_args["type"] == "error"
        assert call_args["error"] == "Conversion failed"

    @pytest.mark.asyncio
    async def test_send_complete(
        self, progress_service: ProgressService, mock_websocket: MagicMock
    ):
        """Test sending completion notification."""
        conversion_id = uuid4()

        await progress_service.register_client(conversion_id, mock_websocket)
        await progress_service.send_complete(conversion_id)

        mock_websocket.send_json.assert_called_once()
        call_args = mock_websocket.send_json.call_args[0][0]
        assert call_args["type"] == "complete"
        assert call_args["status"] == "completed"

    @pytest.mark.asyncio
    async def test_multiple_clients(
        self, progress_service: ProgressService
    ):
        """Test sending updates to multiple clients."""
        conversion_id = uuid4()
        ws1 = MagicMock()
        ws1.send_json = AsyncMock()
        ws2 = MagicMock()
        ws2.send_json = AsyncMock()

        await progress_service.register_client(conversion_id, ws1)
        await progress_service.register_client(conversion_id, ws2)

        assert progress_service.get_client_count(conversion_id) == 2

        await progress_service.send_progress(
            conversion_id,
            progress=0.75,
            status="running"
        )

        ws1.send_json.assert_called_once()
        ws2.send_json.assert_called_once()

    @pytest.mark.asyncio
    async def test_no_clients_does_nothing(
        self, progress_service: ProgressService
    ):
        """Test that sending to no clients does nothing."""
        conversion_id = uuid4()

        # Should not raise
        await progress_service.send_progress(
            conversion_id,
            progress=0.5,
            status="running"
        )

    @pytest.mark.asyncio
    async def test_get_all_conversion_ids(
        self, progress_service: ProgressService, mock_websocket: MagicMock
    ):
        """Test getting all conversion IDs with active connections."""
        id1 = uuid4()
        id2 = uuid4()

        await progress_service.register_client(id1, mock_websocket)
        await progress_service.register_client(id2, mock_websocket)

        ids = progress_service.get_all_conversion_ids()
        assert len(ids) == 2
        assert id1 in ids
        assert id2 in ids
