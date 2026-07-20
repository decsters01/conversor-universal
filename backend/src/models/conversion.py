"""Conversion model for the Conversor Universal application."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, validator

from .enums import ConversionStatus, OutputFormat
from .file import File


class ConversionOptions(BaseModel):
    """Options for conversion."""
    ocr_engine: str = Field(default="easyocr", description="OCR engine to use")
    whisper_model: str = Field(default="base", description="Whisper model size")
    output_directory: Optional[str] = None


class Conversion(BaseModel):
    """Represents a conversion job."""
    id: UUID = Field(default_factory=uuid4)
    input_type: str = Field(..., description="Type of input: 'folder' or 'files'")
    folder_path: Optional[str] = None
    selected_files: Optional[List[str]] = None
    output_directory: str = Field(..., description="Directory where results will be saved")
    output_format: OutputFormat = Field(default=OutputFormat.FULL_TEXT)
    status: ConversionStatus = Field(default=ConversionStatus.PENDING)
    progress: float = Field(default=0.0, ge=0.0, le=1.0)
    files: List[File] = Field(default_factory=list)
    total_files: int = Field(default=0, ge=0)
    processed_files: int = Field(default=0, ge=0)
    successful_files: int = Field(default=0, ge=0)
    failed_files: int = Field(default=0, ge=0)
    errors: List[str] = Field(default_factory=list)
    options: ConversionOptions = Field(default_factory=ConversionOptions)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    estimated_time_remaining: Optional[int] = None  # seconds
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    @validator('folder_path')
    def validate_folder_path(cls, v, values):
        """Ensure folder_path is provided when input_type is folder."""
        input_type = values.get('input_type')
        if input_type == 'folder' and not v:
            raise ValueError('folder_path is required when input_type is folder')
        return v

    @validator('selected_files')
    def validate_selected_files(cls, v, values):
        """Ensure selected_files is provided when input_type is files."""
        input_type = values.get('input_type')
        if input_type == 'files' and not v:
            raise ValueError('selected_files is required when input_type is files')
        return v

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v),
        }


class ConversionCreate(BaseModel):
    """Schema for creating a new conversion."""
    input_type: str = Field(..., description="'folder' or 'files'")
    folder_path: Optional[str] = None
    selected_files: Optional[List[str]] = None
    output_format: OutputFormat = Field(default=OutputFormat.FULL_TEXT)
    output_directory: str = Field(..., description="Directory to save results")
    options: Optional[ConversionOptions] = None


class ConversionResponse(BaseModel):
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


class ConversionListResponse(BaseModel):
    """Response schema for listing conversions."""
    total: int
    limit: int
    offset: int
    conversions: List[ConversionResponse]


class ConversionDetailResponse(BaseModel):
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
    files: List[File]
    errors: List[str]
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    estimated_time_remaining: Optional[int] = None
    created_at: datetime
