"""Enums for the Conversor Universal application."""

from enum import Enum


class FileType(str, Enum):
    """Types of supported files."""
    VIDEO = "video"
    AUDIO = "audio"
    IMAGE = "image"
    PDF = "pdf"
    UNKNOWN = "unknown"


class FileStatus(str, Enum):
    """Status of file conversion."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class OutputFormat(str, Enum):
    """Output format options for conversion."""
    FULL_TEXT = "full_text"  # Complete text conversion
    AUDIO_ONLY = "audio_only"  # Video to audio only
    OCR_ONLY = "ocr_only"  # Image OCR only
    PDF_TEXT = "pdf_text"  # PDF text extraction only
    VIDEO_TO_TEXT = "video_to_text"  # Video to text (full pipeline)
    IMAGE_TO_TEXT = "image_to_text"  # Image to text (OCR)
    AUDIO_TO_TEXT = "audio_to_text"  # Audio to text (transcription)
    VIDEO_TO_AUDIO = "video_to_audio"  # Video to audio only


class ConversionStatus(str, Enum):
    """Status of conversion job."""
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
