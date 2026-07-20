"""Pipeline model for the Conversor Universal application."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from .enums import FileType, OutputFormat


class PipelineStep(BaseModel):
    """Represents a single step in the conversion pipeline."""
    id: str = Field(..., description="Step identifier (e.g., video_to_audio)")
    name: str = Field(..., description="Human-readable step name")
    input_type: FileType = Field(..., description="Input file type for this step")
    output_type: FileType = Field(..., description="Output file type from this step")
    converter: str = Field(..., description="Converter to use for this step")
    status: str = Field(default="pending", description="Step status")
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class PipelineConfig(BaseModel):
    """Configuration for a conversion pipeline."""
    id: UUID = Field(default_factory=uuid4)
    name: str = Field(..., description="Pipeline name")
    description: Optional[str] = None
    input_type: FileType = Field(..., description="Source file type")
    output_format: OutputFormat = Field(..., description="Desired output format")
    steps: List[PipelineStep] = Field(..., description="Ordered list of pipeline steps")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class PipelineProgress(BaseModel):
    """Progress of a running pipeline."""
    pipeline_id: UUID
    current_step: int = Field(default=0, ge=0)
    total_steps: int = Field(..., ge=0)
    current_step_name: Optional[str] = None
    progress: float = Field(default=0.0, ge=0.0, le=1.0)
    status: str = Field(default="running", description="Pipeline status")
    error: Optional[str] = None


class PipelineResult(BaseModel):
    """Result of a completed pipeline."""
    pipeline_id: UUID
    input_file: str
    output_file: str
    output_format: str
    steps_completed: int
    total_steps: int
    processing_time: float  # Total time in seconds
    status: str  # completed, failed
    error: Optional[str] = None
