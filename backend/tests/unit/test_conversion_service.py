"""Unit tests for ConversionService."""

import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from src.services.conversion_service import ConversionService
from src.models.conversion import ConversionCreate
from src.models.enums import ConversionStatus, OutputFormat


@pytest.fixture
def conversion_service():
    """Create ConversionService instance."""
    return ConversionService()


@pytest.fixture
def valid_conversion_create():
    """Create a valid ConversionCreate."""
    return ConversionCreate(
        input_type="folder",
        folder_path="/path/to/input",
        output_format=OutputFormat.FULL_TEXT,
        output_directory="/path/to/output",
    )


@pytest.fixture
def files_conversion_create():
    """Create a ConversionCreate with files."""
    return ConversionCreate(
        input_type="files",
        selected_files=["/path/to/file1.mp4", "/path/to/file2.mp3"],
        output_format=OutputFormat.FULL_TEXT,
        output_directory="/path/to/output",
    )


class TestConversionService:
    """Tests for ConversionService."""

    @pytest.mark.asyncio
    async def test_create_conversion_with_folder(
        self, conversion_service: ConversionService, valid_conversion_create: ConversionCreate
    ):
        """Test creating conversion with folder input."""
        with patch.object(conversion_service, '_validate_folder') as mock_validate:
            mock_validate.return_value = {"valid": True, "total_files": 5}

            result = await conversion_service.create_conversion(valid_conversion_create)

            assert result.id is not None
            assert result.input_type == "folder"
            assert result.status == ConversionStatus.PENDING

    @pytest.mark.asyncio
    async def test_create_conversion_with_files(
        self, conversion_service: ConversionService, files_conversion_create: ConversionCreate
    ):
        """Test creating conversion with files input."""
        with patch.object(conversion_service, '_validate_files') as mock_validate:
            mock_validate.return_value = {"valid": True, "total_files": 2}

            result = await conversion_service.create_conversion(files_conversion_create)

            assert result.id is not None
            assert result.input_type == "files"
            assert result.status == ConversionStatus.PENDING

    @pytest.mark.asyncio
    async def test_create_conversion_rejects_basename_only_paths(
        self, conversion_service: ConversionService, tmp_path: Path
    ):
        """Basename-only paths (browser File.name) must fail; absolute paths must pass."""
        from uuid import uuid4

        audio = tmp_path / f"sample_{uuid4().hex}.mp3"
        audio.write_bytes(b"ID3")

        bad = ConversionCreate(
            input_type="files",
            selected_files=[audio.name],  # basename only — no directory
            output_format=OutputFormat.AUDIO_TO_TEXT,
            output_directory=str(tmp_path / "out"),
        )
        with pytest.raises(ValueError, match="Invalid file"):
            await conversion_service.create_conversion(bad)

        good = ConversionCreate(
            input_type="files",
            selected_files=[str(audio.resolve())],
            output_format=OutputFormat.AUDIO_TO_TEXT,
            output_directory=str(tmp_path / "out"),
        )
        result = await conversion_service.create_conversion(good)
        assert result.total_files == 1
        await conversion_service.cancel_conversion(result.id)

    @pytest.mark.asyncio
    async def test_create_conversion_invalid_folder(
        self, conversion_service: ConversionService, valid_conversion_create: ConversionCreate
    ):
        """Test creating conversion with invalid folder."""
        with patch.object(conversion_service, '_validate_folder') as mock_validate:
            mock_validate.return_value = {"valid": False, "error": "Folder not found"}

            with pytest.raises(ValueError):
                await conversion_service.create_conversion(valid_conversion_create)

    @pytest.mark.asyncio
    async def test_get_conversion(
        self, conversion_service: ConversionService
    ):
        """Test getting a conversion by ID."""
        conversion_id = uuid4()

        # Create a conversion first
        with patch.object(conversion_service, '_storage') as mock_storage:
            mock_storage.get.return_value = MagicMock(id=conversion_id)

            result = await conversion_service.get_conversion(conversion_id)

            assert result is not None
            assert result.id == conversion_id

    @pytest.mark.asyncio
    async def test_get_conversion_not_found(
        self, conversion_service: ConversionService
    ):
        """Test getting a non-existent conversion."""
        with patch.object(conversion_service, '_storage') as mock_storage:
            mock_storage.get.return_value = None

            result = await conversion_service.get_conversion(uuid4())

            assert result is None

    @pytest.mark.asyncio
    async def test_list_conversions(
        self, conversion_service: ConversionService
    ):
        """Test listing conversions."""
        with patch.object(conversion_service, '_storage') as mock_storage:
            mock_storage.list.return_value = {
                "total": 5,
                "limit": 20,
                "offset": 0,
                "conversions": []
            }

            result = await conversion_service.list_conversions(20, 0)

            assert result["total"] == 5
            assert result["limit"] == 20
            assert result["offset"] == 0

    @pytest.mark.asyncio
    async def test_cancel_conversion(
        self, conversion_service: ConversionService
    ):
        """Test cancelling a conversion persists CANCELLED and cancels task."""
        conversion_id = uuid4()

        with patch.object(conversion_service, '_storage') as mock_storage:
            mock_conversion = MagicMock()
            mock_conversion.status = ConversionStatus.RUNNING
            mock_storage.get.return_value = mock_conversion

            mock_task = MagicMock()
            mock_task.done.return_value = False
            conversion_service._tasks[conversion_id] = mock_task

            await conversion_service.cancel_conversion(conversion_id)

            assert mock_conversion.status == ConversionStatus.CANCELLED
            mock_storage.save.assert_called()
            mock_task.cancel.assert_called_once()

    @pytest.mark.asyncio
    async def test_cancel_nonexistent_conversion(
        self, conversion_service: ConversionService
    ):
        """Test cancelling a non-existent conversion."""
        with patch.object(conversion_service, '_storage') as mock_storage:
            mock_storage.get.return_value = None

            with pytest.raises(ValueError):
                await conversion_service.cancel_conversion(uuid4())

    @pytest.mark.asyncio
    async def test_cancel_completed_raises(
        self, conversion_service: ConversionService
    ):
        """Test cancelling a completed conversion is rejected."""
        with patch.object(conversion_service, '_storage') as mock_storage:
            mock_conversion = MagicMock()
            mock_conversion.status = ConversionStatus.COMPLETED
            mock_storage.get.return_value = mock_conversion

            with pytest.raises(ValueError, match="Cannot cancel"):
                await conversion_service.cancel_conversion(uuid4())

    @pytest.mark.asyncio
    async def test_pause_conversion(
        self, conversion_service: ConversionService
    ):
        """Test pausing a conversion."""
        conversion_id = uuid4()

        with patch.object(conversion_service, '_storage') as mock_storage:
            mock_conversion = MagicMock()
            mock_conversion.status = ConversionStatus.RUNNING
            mock_storage.get.return_value = mock_conversion

            await conversion_service.pause_conversion(conversion_id)

            assert mock_conversion.status == ConversionStatus.PAUSED
            mock_storage.save.assert_called()

    @pytest.mark.asyncio
    async def test_resume_conversion(
        self, conversion_service: ConversionService
    ):
        """Test resuming a conversion."""
        conversion_id = uuid4()

        with patch.object(conversion_service, '_storage') as mock_storage:
            mock_conversion = MagicMock()
            mock_conversion.status = ConversionStatus.PAUSED
            mock_storage.get.return_value = mock_conversion

            await conversion_service.resume_conversion(conversion_id)

            assert mock_conversion.status == ConversionStatus.RUNNING
            mock_storage.save.assert_called()

    @pytest.mark.asyncio
    async def test_execute_stops_on_cancel_between_files(
        self, conversion_service: ConversionService
    ):
        """Loop must stop when status becomes CANCELLED between files."""
        from src.models.conversion import Conversion
        from src.models.enums import FileType

        conversion = Conversion(
            id=uuid4(),
            input_type="files",
            selected_files=["a.mp4", "b.mp4"],
            output_directory="/tmp/out",
            output_format=OutputFormat.FULL_TEXT,
            status=ConversionStatus.PENDING,
            total_files=2,
        )
        conversion_service._storage.save(conversion)

        call_count = {"n": 0}

        async def slow_pipeline(*_args, **_kwargs):
            call_count["n"] += 1
            if call_count["n"] == 1:
                # Cancel after first file starts completing
                stored = conversion_service._storage.get(conversion.id)
                stored.status = ConversionStatus.CANCELLED
                conversion_service._storage.save(stored)
            result = MagicMock()
            result.output_file = "/tmp/out/a.txt"
            result.processing_time = 0.1
            result.error = None
            result.status = "completed"
            return result

        with patch.object(
            conversion_service._file_service,
            "get_file_type",
            return_value=FileType.VIDEO,
        ), patch.object(
            conversion_service._pipeline_engine,
            "create_pipeline",
            return_value=MagicMock(),
        ), patch.object(
            conversion_service._pipeline_engine,
            "execute_pipeline",
            side_effect=slow_pipeline,
        ):
            await conversion_service._execute_conversion(conversion.id)

        final = conversion_service._storage.get(conversion.id)
        assert final.status == ConversionStatus.CANCELLED
        assert call_count["n"] == 1

    @pytest.mark.asyncio
    async def test_get_all_results_for_zip(
        self, conversion_service: ConversionService
    ):
        """get_all_results returns stored Result objects for packaging."""
        from src.models.conversion import Conversion
        from src.models.result import Result
        from src.models.enums import FileType

        conversion = Conversion(
            id=uuid4(),
            input_type="files",
            selected_files=["a.mp4"],
            output_directory="/tmp/out",
            output_format=OutputFormat.FULL_TEXT,
            status=ConversionStatus.COMPLETED,
            total_files=1,
        )
        conversion_service._storage.save(conversion)
        result = Result(
            conversion_id=conversion.id,
            file_id=uuid4(),
            original_filename="a.mp4",
            output_filename="a.txt",
            output_path="/tmp/out/a.txt",
            file_type=FileType.VIDEO,
            output_format="full_text",
        )
        conversion_service._storage.save_results(conversion.id, [result])

        results = await conversion_service.get_all_results(conversion.id)
        assert len(results) == 1
        assert results[0].output_filename == "a.txt"

    @pytest.mark.asyncio
    async def test_get_results(
        self, conversion_service: ConversionService
    ):
        """Test getting results for a conversion."""
        conversion_id = uuid4()

        with patch.object(conversion_service, '_storage') as mock_storage:
            mock_storage.get_results.return_value = {
                "total": 3,
                "limit": 20,
                "offset": 0,
                "results": []
            }

            result = await conversion_service.get_results(conversion_id, 20, 0)

            assert result.total == 3
