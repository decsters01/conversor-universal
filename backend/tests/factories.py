"""Test factories for Conversor Universal models."""

import factory
from datetime import datetime
from uuid import uuid4

from src.models.conversion import Conversion, ConversionCreate
from src.models.enums import ConversionStatus, FileStatus, FileType, OutputFormat
from src.models.file import File, FileCreate, FileMetadata
from src.models.result import Result, ResultCreate


class FileMetadataFactory(factory.Factory):
    """Factory for FileMetadata."""
    class Meta:
        model = FileMetadata

    duration = factory.LazyFunction(lambda: 120.5)
    width = factory.LazyFunction(lambda: 1920)
    height = factory.LazyFunction(lambda: 1080)
    bitrate = factory.LazyFunction(lambda: 128000)
    sample_rate = factory.LazyFunction(lambda: 44100)
    channels = factory.LazyFunction(lambda: 2)
    page_count = None


class FileFactory(factory.Factory):
    """Factory for File model."""
    class Meta:
        model = File

    id = factory.LazyFunction(uuid4)
    name = factory.Sequence(lambda n: f"file_{n}.mp4")
    path = factory.LazyAttribute(lambda o: f"/path/to/{o.name}")
    file_type = FileType.VIDEO
    extension = ".mp4"
    size = factory.LazyFunction(lambda: 1024 * 1024)  # 1 MB
    status = FileStatus.PENDING
    error = None
    metadata = factory.SubFactory(FileMetadataFactory)
    conversion_id = factory.LazyFunction(uuid4)
    created_at = factory.LazyFunction(datetime.utcnow)
    updated_at = factory.LazyFunction(datetime.utcnow)


class VideoFileFactory(FileFactory):
    """Factory for video files."""
    name = factory.Sequence(lambda n: f"video_{n}.mp4")
    file_type = FileType.VIDEO
    extension = ".mp4"


class AudioFileFactory(FileFactory):
    """Factory for audio files."""
    name = factory.Sequence(lambda n: f"audio_{n}.mp3")
    file_type = FileType.AUDIO
    extension = ".mp3"


class ImageFileFactory(FileFactory):
    """Factory for image files."""
    name = factory.Sequence(lambda n: f"image_{n}.jpg")
    file_type = FileType.IMAGE
    extension = ".jpg"


class PdfFileFactory(FileFactory):
    """Factory for PDF files."""
    name = factory.Sequence(lambda n: f"document_{n}.pdf")
    file_type = FileType.PDF
    extension = ".pdf"
    metadata = factory.SubFactory(FileMetadataFactory, page_count=10)


class ConversionFactory(factory.Factory):
    """Factory for Conversion model."""
    class Meta:
        model = Conversion

    id = factory.LazyFunction(uuid4)
    input_type = "folder"
    folder_path = "/path/to/input"
    selected_files = None
    output_directory = "/path/to/output"
    output_format = OutputFormat.FULL_TEXT
    status = ConversionStatus.PENDING
    progress = 0.0
    files = factory.LazyFunction(list)
    total_files = 5
    processed_files = 0
    successful_files = 0
    failed_files = 0
    errors = factory.LazyFunction(list)
    started_at = None
    completed_at = None
    estimated_time_remaining = None
    created_at = factory.LazyFunction(datetime.utcnow)
    updated_at = factory.LazyFunction(datetime.utcnow)


class ConversionCreateFactory(factory.Factory):
    """Factory for ConversionCreate schema."""
    class Meta:
        model = ConversionCreate

    input_type = "folder"
    folder_path = "/path/to/input"
    selected_files = None
    output_format = OutputFormat.FULL_TEXT
    output_directory = "/path/to/output"


class ResultFactory(factory.Factory):
    """Factory for Result model."""
    class Meta:
        model = Result

    id = factory.LazyFunction(uuid4)
    conversion_id = factory.LazyFunction(uuid4)
    file_id = factory.LazyFunction(uuid4)
    original_filename = "video.mp4"
    output_filename = "video_converted.txt"
    output_path = "/path/to/output/video_converted.txt"
    file_type = FileType.VIDEO
    output_format = "text"
    text_content = "This is the transcribed text from the video."
    error = None
    processing_time = 45.5
    created_at = factory.LazyFunction(datetime.utcnow)


class ResultCreateFactory(factory.Factory):
    """Factory for ResultCreate schema."""
    class Meta:
        model = ResultCreate

    conversion_id = factory.LazyFunction(uuid4)
    file_id = factory.LazyFunction(uuid4)
    original_filename = "video.mp4"
    output_filename = "video_converted.txt"
    output_path = "/path/to/output/video_converted.txt"
    file_type = FileType.VIDEO
    output_format = "text"
    text_content = "This is the transcribed text from the video."
    error = None
    processing_time = 45.5
