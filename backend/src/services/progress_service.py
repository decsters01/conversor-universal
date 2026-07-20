"""Progress service for the Conversor Universal application."""

import asyncio
import json
from typing import Dict, List, Optional, Set
from uuid import UUID

from fastapi import WebSocket


class ProgressService:
    """Service for managing WebSocket progress updates."""

    def __init__(self):
        """Initialize progress service."""
        # Map of conversion_id to set of connected WebSocket clients
        self._clients: Dict[UUID, Set[WebSocket]] = {}

    async def register_client(
        self,
        conversion_id: UUID,
        websocket: WebSocket,
    ) -> None:
        """
        Register a WebSocket client for progress updates.

        Args:
            conversion_id: Conversion ID to subscribe to
            websocket: WebSocket connection
        """
        if conversion_id not in self._clients:
            self._clients[conversion_id] = set()

        self._clients[conversion_id].add(websocket)

    async def unregister_client(
        self,
        conversion_id: UUID,
        websocket: WebSocket,
    ) -> None:
        """
        Unregister a WebSocket client.

        Args:
            conversion_id: Conversion ID
            websocket: WebSocket connection
        """
        if conversion_id in self._clients:
            self._clients[conversion_id].discard(websocket)

            # Clean up empty sets
            if not self._clients[conversion_id]:
                del self._clients[conversion_id]

    async def send_progress(
        self,
        conversion_id: UUID,
        progress: float,
        status: str,
        message: Optional[str] = None,
        file_name: Optional[str] = None,
    ) -> None:
        """
        Send progress update to all connected clients.

        Args:
            conversion_id: Conversion ID
            progress: Progress value (0.0 to 1.0)
            status: Current status
            message: Optional status message
            file_name: Optional current file name
        """
        if conversion_id not in self._clients:
            return

        # Create progress message
        progress_message = {
            "type": "progress",
            "conversion_id": str(conversion_id),
            "progress": progress,
            "status": status,
            "message": message,
            "file_name": file_name,
        }

        # Send to all connected clients
        disconnected_clients = set()
        for websocket in self._clients[conversion_id]:
            try:
                await websocket.send_json(progress_message)
            except Exception:
                disconnected_clients.add(websocket)

        # Clean up disconnected clients
        for client in disconnected_clients:
            await self.unregister_client(conversion_id, client)

    async def send_status(
        self,
        conversion_id: UUID,
        status: str,
        message: Optional[str] = None,
    ) -> None:
        """
        Send status update to all connected clients.

        Args:
            conversion_id: Conversion ID
            status: New status
            message: Optional status message
        """
        if conversion_id not in self._clients:
            return

        status_message = {
            "type": "status",
            "conversion_id": str(conversion_id),
            "status": status,
            "message": message,
        }

        disconnected_clients = set()
        for websocket in self._clients[conversion_id]:
            try:
                await websocket.send_json(status_message)
            except Exception:
                disconnected_clients.add(websocket)

        for client in disconnected_clients:
            await self.unregister_client(conversion_id, client)

    async def send_error(
        self,
        conversion_id: UUID,
        error: str,
        file_name: Optional[str] = None,
    ) -> None:
        """
        Send error update to all connected clients.

        Args:
            conversion_id: Conversion ID
            error: Error message
            file_name: Optional file that caused the error
        """
        if conversion_id not in self._clients:
            return

        error_message = {
            "type": "error",
            "conversion_id": str(conversion_id),
            "error": error,
            "file_name": file_name,
        }

        disconnected_clients = set()
        for websocket in self._clients[conversion_id]:
            try:
                await websocket.send_json(error_message)
            except Exception:
                disconnected_clients.add(websocket)

        for client in disconnected_clients:
            await self.unregister_client(conversion_id, client)

    async def send_complete(
        self,
        conversion_id: UUID,
        message: Optional[str] = None,
    ) -> None:
        """
        Send completion notification to all connected clients.

        Args:
            conversion_id: Conversion ID
            message: Optional completion message
        """
        if conversion_id not in self._clients:
            return

        complete_message = {
            "type": "complete",
            "conversion_id": str(conversion_id),
            "status": "completed",
            "message": message or "Conversão concluída com sucesso",
        }

        disconnected_clients = set()
        for websocket in self._clients[conversion_id]:
            try:
                await websocket.send_json(complete_message)
            except Exception:
                disconnected_clients.add(websocket)

        for client in disconnected_clients:
            await self.unregister_client(conversion_id, client)

    def get_client_count(self, conversion_id: UUID) -> int:
        """
        Get number of connected clients for a conversion.

        Args:
            conversion_id: Conversion ID

        Returns:
            Number of connected clients
        """
        return len(self._clients.get(conversion_id, set()))

    def get_all_conversion_ids(self) -> List[UUID]:
        """
        Get all conversion IDs with active connections.

        Returns:
            List of conversion IDs
        """
        return list(self._clients.keys())
