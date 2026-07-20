"""Unit tests for FileService."""

import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from src.services.file_service import FileService
from src.models.enums import FileType, FileStatus


@pytest.fixture
def file_service():
    """Create FileService instance."""
    return FileService()


@pytest.fixture
def mock_folder_with_files(tmp_path):
    """Create a folder with various file types."""
    (tmp_path / "video.mp4").write_bytes(b"video")
    (tmp_path / "audio.mp3").write_bytes(b"audio")
    (tmp_path / "image.jpg").write_bytes(b"image")
    (tmp_path / "document.pdf").write_bytes(b"pdf")
    (tmp_path / "notes.txt").write_bytes(b"text")  # Unsupported
    return tmp_path


class TestFileService:
    """Tests for FileService."""

    def test_scan_folder(self, file_service: FileService, mock_folder_with_files: Path):
        """Test scanning a folder for files."""
        files = file_service.scan_folder(str(mock_folder_with_files))

        # Should find 4 supported files (excluding .txt)
        assert len(files) == 4

    def test_scan_folder_recursive(self, file_service: FileService, tmp_path: Path):
        """Test recursive folder scanning."""
        # Create subdirectory with files
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        (subdir / "video.mp4").write_bytes(b"video")
        (tmp_path / "audio.mp3").write_bytes(b"audio")

        files = file_service.scan_folder(str(tmp_path), recursive=True)
        assert len(files) == 2

    def test_scan_folder_non_recursive(self, file_service: FileService, tmp_path: Path):
        """Test non-recursive folder scanning."""
        # Create subdirectory with files
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        (subdir / "video.mp4").write_bytes(b"video")
        (tmp_path / "audio.mp3").write_bytes(b"audio")

        files = file_service.scan_folder(str(tmp_path), recursive=False)
        assert len(files) == 1

    def test_get_file_type(self, file_service: FileService):
        """Test file type detection."""
        assert file_service.get_file_type(".mp4") == FileType.VIDEO
        assert file_service.get_file_type(".mp3") == FileType.AUDIO
        assert file_service.get_file_type(".jpg") == FileType.IMAGE
        assert file_service.get_file_type(".pdf") == FileType.PDF
        assert file_service.get_file_type(".txt") == FileType.UNKNOWN

    def test_validate_file(self, file_service: FileService, tmp_path: Path):
        """Test file validation."""
        valid_file = tmp_path / "video.mp4"
        valid_file.write_bytes(b"video")

        assert file_service.validate_file(str(valid_file)) is True

    def test_validate_nonexistent_file(self, file_service: FileService):
        """Test validation of non-existent file."""
        assert file_service.validate_file("/nonexistent/file.mp4") is False

    def test_get_file_size(self, file_service: FileService, tmp_path: Path):
        """Test getting file size."""
        test_file = tmp_path / "test.mp4"
        test_file.write_bytes(b"test content")

        size = file_service.get_file_size(str(test_file))
        assert size > 0

    def test_create_file_info(self, file_service: FileService, tmp_path: Path):
        """Test creating file info."""
        test_file = tmp_path / "video.mp4"
        test_file.write_bytes(b"video content")

        file_info = file_service.create_file_info(str(test_file))

        assert file_info.name == "video.mp4"
        assert file_info.path == str(test_file)
        assert file_info.file_type == FileType.VIDEO
        assert file_info.extension == ".mp4"
        assert file_info.size > 0
        assert file_info.status == FileStatus.PENDING

    def test_validate_folder(self, file_service: FileService, mock_folder_with_files: Path):
        """Test folder validation."""
        result = file_service.validate_folder(str(mock_folder_with_files))

        assert result["valid"] is True
        assert result["total_files"] == 4
        assert result["supported_files"] == 4
        assert result["files_by_type"]["video"] == 1
        assert result["files_by_type"]["audio"] == 1
        assert result["files_by_type"]["image"] == 1
        assert result["files_by_type"]["pdf"] == 1

    def test_validate_empty_folder(self, file_service: FileService, tmp_path: Path):
        """Test validation of empty folder."""
        empty_folder = tmp_path / "empty"
        empty_folder.mkdir()

        result = file_service.validate_folder(str(empty_folder))

        assert result["valid"] is False
        assert result["total_files"] == 0

    def test_validate_nonexistent_folder(self, file_service: FileService):
        """Test validation of non-existent folder."""
        result = file_service.validate_folder("/nonexistent/folder")

        assert result["valid"] is False
        assert len(result["errors"]) > 0

    def test_batch_create_file_info(self, file_service: FileService, mock_folder_with_files: Path):
        """Test batch creating file info."""
        files = file_service.scan_folder(str(mock_folder_with_files))
        file_infos = [file_service.create_file_info(str(f)) for f in files]

        assert len(file_infos) == 4
        for info in file_infos:
            assert info.name is not None
            assert info.file_type != FileType.UNKNOWN
