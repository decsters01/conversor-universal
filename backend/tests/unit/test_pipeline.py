"""Unit tests for PipelineEngine."""

import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from src.pipeline.engine import PipelineEngine
from src.models.enums import FileType, OutputFormat
from src.models.pipeline import PipelineStep


@pytest.fixture
def pipeline_engine():
    """Create PipelineEngine instance."""
    return PipelineEngine()


@pytest.fixture
def mock_converters():
    """Create mock converters."""
    video_converter = MagicMock()
    video_converter.convert = AsyncMock(return_value=Path("/output/audio.mp3"))

    audio_converter = MagicMock()
    audio_converter.convert = AsyncMock(return_value=Path("/output/text.txt"))

    return {
        FileType.VIDEO: video_converter,
        FileType.AUDIO: audio_converter,
    }


class TestPipelineEngine:
    """Tests for PipelineEngine."""

    def test_create_pipeline_video_to_text(self, pipeline_engine: PipelineEngine):
        """Test creating pipeline for video to text conversion."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.VIDEO,
            output_format=OutputFormat.VIDEO_TO_TEXT
        )

        assert pipeline.input_type == FileType.VIDEO
        assert pipeline.output_format == OutputFormat.VIDEO_TO_TEXT
        assert len(pipeline.steps) == 2
        assert pipeline.steps[0].id == "video_to_audio"
        assert pipeline.steps[1].id == "audio_to_text"

    def test_create_pipeline_audio_to_text(self, pipeline_engine: PipelineEngine):
        """Test creating pipeline for audio to text conversion."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.AUDIO,
            output_format=OutputFormat.AUDIO_TO_TEXT
        )

        assert pipeline.input_type == FileType.AUDIO
        assert pipeline.output_format == OutputFormat.AUDIO_TO_TEXT
        assert len(pipeline.steps) == 1
        assert pipeline.steps[0].id == "audio_to_text"

    def test_create_pipeline_image_to_text(self, pipeline_engine: PipelineEngine):
        """Test creating pipeline for image to text conversion."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.IMAGE,
            output_format=OutputFormat.IMAGE_TO_TEXT
        )

        assert pipeline.input_type == FileType.IMAGE
        assert pipeline.output_format == OutputFormat.IMAGE_TO_TEXT
        assert len(pipeline.steps) == 1
        assert pipeline.steps[0].id == "image_ocr"

    def test_create_pipeline_pdf_to_text(self, pipeline_engine: PipelineEngine):
        """Test creating pipeline for PDF to text conversion."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.PDF,
            output_format=OutputFormat.PDF_TEXT
        )

        assert pipeline.input_type == FileType.PDF
        assert pipeline.output_format == OutputFormat.PDF_TEXT
        assert len(pipeline.steps) == 1
        assert pipeline.steps[0].id == "pdf_extract"

    def test_create_pipeline_video_to_audio(self, pipeline_engine: PipelineEngine):
        """Test creating pipeline for video to audio conversion."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.VIDEO,
            output_format=OutputFormat.AUDIO_ONLY
        )

        assert pipeline.input_type == FileType.VIDEO
        assert pipeline.output_format == OutputFormat.AUDIO_ONLY
        assert len(pipeline.steps) == 1
        assert pipeline.steps[0].id == "video_to_audio"

    @pytest.mark.asyncio
    async def test_execute_pipeline_video_to_text(
        self, pipeline_engine: PipelineEngine, mock_converters: dict
    ):
        """Test executing video to text pipeline."""
        input_path = Path("/input/video.mp4")
        output_dir = Path("/output")

        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.VIDEO,
            output_format=OutputFormat.VIDEO_TO_TEXT
        )

        result = await pipeline_engine.execute_pipeline(
            pipeline,
            input_path,
            output_dir,
            converters=mock_converters
        )

        assert result.status == "completed"
        assert result.steps_completed == 2

    @pytest.mark.asyncio
    async def test_execute_pipeline_handles_step_failure(
        self, pipeline_engine: PipelineEngine
    ):
        """Test that pipeline handles step failures."""
        failing_converter = MagicMock()
        failing_converter.convert = AsyncMock(side_effect=Exception("Conversion failed"))

        converters = {
            FileType.VIDEO: failing_converter,
        }

        input_path = Path("/input/video.mp4")
        output_dir = Path("/output")

        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.VIDEO,
            output_format=OutputFormat.AUDIO_ONLY
        )

        result = await pipeline_engine.execute_pipeline(
            pipeline,
            input_path,
            output_dir,
            converters=converters
        )

        assert result.status == "failed"
        assert result.error is not None

    @pytest.mark.asyncio
    async def test_execute_pipeline_reports_progress(
        self, pipeline_engine: PipelineEngine, mock_converters: dict
    ):
        """Test that pipeline reports progress."""
        progress_updates = []

        async def progress_callback(progress: float, step_name: str):
            progress_updates.append((progress, step_name))

        input_path = Path("/input/video.mp4")
        output_dir = Path("/output")

        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.VIDEO,
            output_format=OutputFormat.VIDEO_TO_TEXT
        )

        await pipeline_engine.execute_pipeline(
            pipeline,
            input_path,
            output_dir,
            converters=mock_converters,
            progress_callback=progress_callback
        )

        assert len(progress_updates) > 0
        # Progress should increase
        assert progress_updates[-1][0] >= progress_updates[0][0]

    def test_pipeline_steps_order(self, pipeline_engine: PipelineEngine):
        """Test that pipeline steps are in correct order."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.VIDEO,
            output_format=OutputFormat.VIDEO_TO_TEXT
        )

        # Video to audio should come before audio to text
        step_ids = [step.id for step in pipeline.steps]
        assert step_ids.index("video_to_audio") < step_ids.index("audio_to_text")

    def test_pipeline_step_properties(self, pipeline_engine: PipelineEngine):
        """Test that pipeline steps have correct properties."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.VIDEO,
            output_format=OutputFormat.VIDEO_TO_TEXT
        )

        video_step = pipeline.steps[0]
        assert video_step.input_type == FileType.VIDEO
        assert video_step.output_type == FileType.AUDIO

        audio_step = pipeline.steps[1]
        assert audio_step.input_type == FileType.AUDIO
        assert audio_step.output_type == FileType.PDF  # Text output
