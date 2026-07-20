"""Unit tests for PackagingService."""

import zipfile
from pathlib import Path
from uuid import uuid4

import pytest

from src.models.enums import FileType
from src.models.result import Result
from src.services.packaging_service import PackagingService


@pytest.fixture
def packaging_service(tmp_path, monkeypatch):
    """PackagingService with temp dir under pytest tmp."""
    service = PackagingService()
    service._temp_dir = tmp_path / "zips"
    service._temp_dir.mkdir()
    return service


@pytest.fixture
def sample_result(tmp_path):
    """Result pointing at a real output file."""
    out = tmp_path / "out.txt"
    out.write_text("hello", encoding="utf-8")
    return Result(
        conversion_id=uuid4(),
        file_id=uuid4(),
        original_filename="in.mp4",
        output_filename="out.txt",
        output_path=str(out),
        file_type=FileType.VIDEO,
        output_format="full_text",
    )


class TestPackagingService:
    """Tests for ZIP packaging."""

    @pytest.mark.asyncio
    async def test_create_zip_includes_results(
        self, packaging_service: PackagingService, sample_result: Result
    ):
        """ZIP must contain real result files."""
        conversion_id = sample_result.conversion_id
        zip_path = await packaging_service.create_zip(
            conversion_id, [sample_result]
        )

        assert zip_path.exists()
        with zipfile.ZipFile(zip_path, "r") as zf:
            names = zf.namelist()
            assert "out.txt" in names
            assert zf.read("out.txt") == b"hello"

    @pytest.mark.asyncio
    async def test_create_zip_without_results_raises(
        self, packaging_service: PackagingService
    ):
        """Calling create_zip without results must fail (no empty ZIP)."""
        with pytest.raises(ValueError, match="No results"):
            await packaging_service.create_zip(uuid4(), None)

        with pytest.raises(ValueError, match="No results"):
            await packaging_service.create_zip(uuid4(), [])

    @pytest.mark.asyncio
    async def test_create_zip_missing_files_raises(
        self, packaging_service: PackagingService
    ):
        """Results whose files do not exist must not produce an empty ZIP."""
        result = Result(
            conversion_id=uuid4(),
            file_id=uuid4(),
            original_filename="in.mp4",
            output_filename="missing.txt",
            output_path="/nonexistent/missing.txt",
            file_type=FileType.VIDEO,
            output_format="full_text",
        )
        with pytest.raises(ValueError, match="No output files"):
            await packaging_service.create_zip(result.conversion_id, [result])
