"""Conversion schemas for the Conversor Universal API."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, validator

from ..models.enums import ConversionStatus, OutputFormat
from ..models.file import FileResponse


class ConversionOptionsSchema(BaseModel):
    """Schema for conversion options."""
    ocr_engine: str = Field(default="easyocr", description="OCR engine to use")
    whisper_model: str = Field(default="base", description="Whisper model size")
    output_directory: Optional[str] = None


class ConversionCreateSchema(BaseModel):
    """Schema for creating a new conversion."""
    input_type: str = Field(..., description="'folder' or 'files'")
    folder_path: Optional[str] = Field(None, description="Path to input folder")
    selected_files: Optional[List[str]] = Field(None, description="List of file paths")
    output_format: OutputFormat = Field(
        default=OutputFormat.FULL_TEXT,
        description="Desired output format"
    )
    output_directory: str = Field(..., description="Directory to save results")
    options: Optional[ConversionOptionsSchema] = None

    @validator('input_type')
    def validate_input_type(cls, v):
        """Validate input type."""
        if v not in ['folder', 'files']:
            raise ValueError('input_type must be "folder" or "files"')
        return v

    @validator('folder_path')
    def validate_folder_path(cls, v, values):
        """Validate folder_path is provided when input_type is folder."""
        if values.get('input_type') == 'folder' and not v:
            raise ValueError('folder_path is required when input_type is folder')
        return v

    @validator('selected_files')
    def validate_selected_files(cls, v, values):
        """Validate selected_files is provided when input_type is files."""
        if values.get('input_type') == 'files' and not v:
            raise ValueError('selected_files is required when input_type is files')
        return v


class ConversionResponseSchema(BaseModel):
    """Response schema for conversion."""
    id: UUID
    input_type: str
    folder_path: Optional[str] = None
    output_format: OutputFormat
    output_directory: str
    status: ConversionStatus
    progress: float
    total_files: int
    processed_files: int
    successful_files: int
    failed_files: int
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    estimated_time_remaining: Optional[int] = None
    created_at: datetime


class ConversionListResponseSchema(BaseModel):
    """Response schema for listing conversions."""
    total: int
    limit: int
    offset: int
    conversions: List[ConversionResponseSchema]


class ConversionDetailResponseSchema(BaseModel):
    """Detailed response schema for conversion."""
    id: UUID
    input_type: str
    folder_path: Optional[str] = None
    output_format: OutputFormat
    output_directory: str
    status: ConversionStatus
    progress: float
    total_files: int
    processed_files: int
    successful_files: int
    failed_files: int
    files: List[FileResponse]
    errors: List[str]
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    estimated_time_remaining: Optional[int] = None
    created_at: datetime


class ConversionUpdateSchema(BaseModel):
    """Schema for updating a conversion."""
    status: Optional[ConversionStatus] = None
    progress: Optional[float] = Field(None, ge=0.0, le=1.0)
    processed_files: Optional[int] = Field(None, ge=0)
    successful_files: Optional[int] = Field(None, ge=0)
    failed_files: Optional[int] = Field(None, ge=0)
    errors: Optional[List[str]] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    estimated_time_remaining: Optional[int] = None


class ConversionFilterSchema(BaseModel):
    """Schema for filtering conversions."""
    status: Optional[ConversionStatus] = None
    input_type: Optional[str] = None
    output_format: Optional[OutputFormat] = None
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
