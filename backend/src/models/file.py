"""File model for the Conversor Universal application."""

from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from .enums import FileStatus, FileType


class FileMetadata(BaseModel):
    """Metadata for media files."""
    duration: Optional[float] = None  # Duration in seconds for audio/video
    width: Optional[int] = None  # Width in pixels for images/video
    height: Optional[int] = None  # Height in pixels for images/video
    bitrate: Optional[int] = None  # Bitrate for audio/video
    sample_rate: Optional[int] = None  # Sample rate for audio
    channels: Optional[int] = None  # Audio channels
    page_count: Optional[int] = None  # Page count for PDFs


class File(BaseModel):
    """Represents a file in the system."""
    id: UUID = Field(default_factory=uuid4)
    name: str = Field(..., min_length=1, description="File name with extension")
    path: str = Field(..., description="Full path to the file")
    file_type: FileType = Field(default=FileType.UNKNOWN)
    extension: str = Field(..., description="File extension (e.g., .mp4, .pdf)")
    size: int = Field(..., ge=0, description="File size in bytes")
    status: FileStatus = Field(default=FileStatus.PENDING)
    error: Optional[str] = None
    metadata: FileMetadata = Field(default_factory=FileMetadata)
    conversion_id: Optional[UUID] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v),
        }


class FileCreate(BaseModel):
    """Schema for creating a new file."""
    name: str = Field(..., min_length=1)
    path: str = Field(...)
    file_type: FileType = Field(default=FileType.UNKNOWN)
    extension: str = Field(...)
    size: int = Field(..., ge=0)


class FileUpdate(BaseModel):
    """Schema for updating a file."""
    status: Optional[FileStatus] = None
    error: Optional[str] = None
    metadata: Optional[FileMetadata] = None


class FileResponse(BaseModel):
    """Response schema for file."""
    id: UUID
    name: str
    path: str
    file_type: FileType
    extension: str
    size: int
    status: FileStatus
    error: Optional[str] = None
    metadata: FileMetadata
    created_at: datetime
    updated_at: datetime
