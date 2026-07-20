"""P0 tests: real cancel, ZIP with results, WebSocket path alignment."""

from __future__ import annotations

import asyncio
import zipfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.models.conversion import ConversionCreate
from src.models.enums import ConversionStatus, FileType, OutputFormat
from src.models.result import Result
from src.services.conversion_service import ConversionService
from src.services.packaging_service import PackagingService
from src.services.progress_service import ProgressService


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


class TestCancelReal:
    """Cancel must stop the conversion loop."""

    @pytest.mark.asyncio
    async def test_cancel_stops_remaining_files(self, tmp_path: Path):
        service = ConversionService(progress_service=ProgressService())
        out = tmp_path / "out"
        out.mkdir()
        f1 = tmp_path / "a.txt"
        f2 = tmp_path / "b.txt"
        f1.write_text("a")
        f2.write_text("b")

        create = ConversionCreate(
            input_type="files",
            selected_files=[str(f1), str(f2)],
            output_format=OutputFormat.FULL_TEXT,
            output_directory=str(out),
        )

        call_count = {"n": 0}

        async def slow_pipeline(*_args, **_kwargs):
            call_count["n"] += 1
            await asyncio.sleep(0.3)
            result = MagicMock()
            result.status = "completed"
            result.output_file = str(out / f"out_{call_count['n']}.txt")
            Path(result.output_file).write_text("ok")
            result.processing_time = 0.1
            result.error = None
            return result

        with (
            patch.object(service, "_validate_files", return_value={"valid": True, "total_files": 2}),
            patch.object(service._file_service, "get_file_type", return_value=FileType.IMAGE),
            patch.object(service._pipeline_engine, "create_pipeline", return_value=MagicMock()),
            patch.object(service._pipeline_engine, "execute_pipeline", side_effect=slow_pipeline),
        ):
            conversion = await service.create_conversion(create)
            await asyncio.sleep(0.05)
            await service.cancel_conversion(conversion.id)
            await asyncio.sleep(0.5)

            final = await service.get_conversion(conversion.id)
            assert final is not None
            assert final.status == ConversionStatus.CANCELLED
            assert call_count["n"] <= 1


class TestZipWithResults:
    """ZIP download must include real result files."""

    @pytest.mark.asyncio
    async def test_create_zip_includes_files(self, tmp_path: Path):
        packaging = PackagingService()
        packaging._temp_dir = tmp_path / "zips"
        packaging._temp_dir.mkdir()

        out_file = tmp_path / "result.txt"
        out_file.write_text("conteudo convertido", encoding="utf-8")

        results = [
            Result(
                id=uuid4(),
                conversion_id=uuid4(),
                file_id=uuid4(),
                original_filename="in.mp3",
                output_filename="result.txt",
                output_path=str(out_file),
                file_type=FileType.AUDIO,
                output_format=OutputFormat.FULL_TEXT.value,
                processing_time=1.0,
                error=None,
            )
        ]

        zip_path = await packaging.create_zip(uuid4(), results)
        assert zip_path.exists()
        with zipfile.ZipFile(zip_path, "r") as zf:
            names = zf.namelist()
            assert "result.txt" in names
            assert zf.read("result.txt").decode("utf-8") == "conteudo convertido"

    @pytest.mark.asyncio
    async def test_create_zip_empty_raises(self, tmp_path: Path):
        packaging = PackagingService()
        packaging._temp_dir = tmp_path / "zips"
        packaging._temp_dir.mkdir()

        with pytest.raises(ValueError, match="No output files|No results"):
            await packaging.create_zip(uuid4(), [])


class TestWebSocketAligned:
    """WebSocket must be reachable at /ws/conversions/{id}."""

    def test_ws_route_accepts_connection(self, client: TestClient):
        conversion_id = str(uuid4())
        with client.websocket_connect(f"/ws/conversions/{conversion_id}") as ws:
            assert ws is not None
            ws.send_text("ping")
