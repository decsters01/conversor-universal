"""Result schemas for the Conversor Universal API."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from ..models.enums import FileType


class ResultCreateSchema(BaseModel):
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


class ResultResponseSchema(BaseModel):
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


class ResultDetailResponseSchema(BaseModel):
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


class ResultListResponseSchema(BaseModel):
    """Response schema for listing results."""
    total: int
    limit: int
    offset: int
    results: List[ResultResponseSchema]


class ResultDownloadResponseSchema(BaseModel):
    """Response schema for downloading a result."""
    id: UUID
    original_filename: str
    output_filename: str
    file_type: FileType
    file_size: int
    download_url: str


class ResultFilterSchema(BaseModel):
    """Schema for filtering results."""
    conversion_id: Optional[UUID] = None
    file_type: Optional[FileType] = None
    output_format: Optional[str] = None
    has_error: Optional[bool] = None
