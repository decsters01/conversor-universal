"""Result model for the Conversor Universal application."""

from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from .enums import FileType


class Result(BaseModel):
    """Represents a conversion result."""
    id: UUID = Field(default_factory=uuid4)
    conversion_id: UUID = Field(..., description="ID of the parent conversion")
    file_id: UUID = Field(..., description="ID of the source file")
    original_filename: str = Field(..., description="Original filename")
    output_filename: str = Field(..., description="Output filename")
    output_path: str = Field(..., description="Full path to output file")
    file_type: FileType = Field(..., description="Type of source file")
    output_format: str = Field(..., description="Format of output (text, audio, etc.)")
    text_content: Optional[str] = Field(default=None, description="Extracted text content")
    error: Optional[str] = None
    processing_time: Optional[float] = None  # Time in seconds
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v),
        }


class ResultCreate(BaseModel):
    """Schema for creating a new result."""
    conversion_id: UUID
    file_id: UUID
    original_filename: str
    output_filename: str
    output_path: str
    file_type: FileType
    output_format: str
    text_content: Optional[str] = None
    error: Optional[str] = None
    processing_time: Optional[float] = None


class ResultResponse(BaseModel):
    """Response schema for result."""
    id: UUID
    conversion_id: UUID
    file_id: UUID
    original_filename: str
    output_filename: str
    file_type: FileType
    output_format: str
    error: Optional[str] = None
    processing_time: Optional[float] = None
    created_at: datetime


class ResultDetailResponse(BaseModel):
    """Detailed response schema for result."""
    id: UUID
    conversion_id: UUID
    file_id: UUID
    original_filename: str
    output_filename: str
    output_path: str
    file_type: FileType
    output_format: str
    text_content: Optional[str] = None
    error: Optional[str] = None
    processing_time: Optional[float] = None
    created_at: datetime


class ResultListResponse(BaseModel):
    """Response schema for listing results."""
    total: int
    limit: int
    offset: int
    results: list[ResultResponse]


class ResultDownloadResponse(BaseModel):
    """Response schema for downloading a result."""
    id: UUID
    original_filename: str
    output_filename: str
    file_type: FileType
    file_size: int
    download_url: str
