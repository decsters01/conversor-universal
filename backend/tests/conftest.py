"""Pytest configuration and fixtures for Conversor Universal tests."""

import asyncio
import os
import shutil
import tempfile
from pathlib import Path
from typing import AsyncGenerator, Generator
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.models.conversion import Conversion, ConversionCreate
from src.models.enums import ConversionStatus, FileType, OutputFormat
from src.models.file import File


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def client() -> Generator:
    """Create test client for FastAPI."""
    with TestClient(app) as c:
        yield c


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create temporary directory for tests."""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def sample_video_file(temp_dir: Path) -> Path:
    """Create a sample video file for testing."""
    video_path = temp_dir / "sample_video.mp4"
    video_path.write_bytes(b"fake video content")
    return video_path


@pytest.fixture
def sample_audio_file(temp_dir: Path) -> Path:
    """Create a sample audio file for testing."""
    audio_path = temp_dir / "sample_audio.mp3"
    audio_path.write_bytes(b"fake audio content")
    return audio_path


@pytest.fixture
def sample_image_file(temp_dir: Path) -> Path:
    """Create a sample image file for testing."""
    image_path = temp_dir / "sample_image.jpg"
    image_path.write_bytes(b"fake image content")
    return image_path


@pytest.fixture
def sample_pdf_file(temp_dir: Path) -> Path:
    """Create a sample PDF file for testing."""
    pdf_path = temp_dir / "sample_document.pdf"
    pdf_path.write_bytes(b"fake pdf content")
    return pdf_path


@pytest.fixture
def sample_file() -> File:
    """Create a sample File model."""
    return File(
        id=uuid4(),
        name="test_video.mp4",
        path="/path/to/test_video.mp4",
        file_type=FileType.VIDEO,
        extension=".mp4",
        size=1024 * 1024,  # 1 MB
    )


@pytest.fixture
def sample_conversion() -> Conversion:
    """Create a sample Conversion model."""
    return Conversion(
        id=uuid4(),
        input_type="folder",
        folder_path="/path/to/input",
        output_directory="/path/to/output",
        output_format=OutputFormat.FULL_TEXT,
        status=ConversionStatus.PENDING,
        total_files=5,
    )


@pytest.fixture
def sample_conversion_create() -> ConversionCreate:
    """Create a sample ConversionCreate schema."""
    return ConversionCreate(
        input_type="folder",
        folder_path="/path/to/input",
        output_format=OutputFormat.FULL_TEXT,
        output_directory="/path/to/output",
    )


@pytest.fixture
def mixed_files_dir(temp_dir: Path) -> Path:
    """Create directory with mixed file types."""
    # Create subdirectories
    videos_dir = temp_dir / "videos"
    audios_dir = temp_dir / "audios"
    images_dir = temp_dir / "images"
    docs_dir = temp_dir / "documents"

    videos_dir.mkdir()
    audios_dir.mkdir()
    images_dir.mkdir()
    docs_dir.mkdir()

    # Create sample files
    (videos_dir / "video1.mp4").write_bytes(b"video content 1")
    (videos_dir / "video2.avi").write_bytes(b"video content 2")
    (audios_dir / "audio1.mp3").write_bytes(b"audio content 1")
    (audios_dir / "audio2.wav").write_bytes(b"audio content 2")
    (images_dir / "image1.jpg").write_bytes(b"image content 1")
    (images_dir / "image2.png").write_bytes(b"image content 2")
    (docs_dir / "document1.pdf").write_bytes(b"pdf content 1")

    return temp_dir


@pytest.fixture
def empty_dir(temp_dir: Path) -> Path:
    """Create empty directory."""
    empty_path = temp_dir / "empty"
    empty_path.mkdir()
    return empty_path


@pytest.fixture
def unsupported_files_dir(temp_dir: Path) -> Path:
    """Create directory with unsupported file types."""
    (temp_dir / "file.txt").write_bytes(b"text content")
    (temp_dir / "file.doc").write_bytes(b"doc content")
    (temp_dir / "file.zip").write_bytes(b"zip content")
    return temp_dir
