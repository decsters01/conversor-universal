"""Unit tests for output format selection logic."""

import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from src.pipeline.engine import PipelineEngine
from src.models.enums import FileType, OutputFormat


@pytest.fixture
def pipeline_engine():
    """Create PipelineEngine instance."""
    return PipelineEngine()


class TestOutputFormatSelection:
    """Tests for output format selection logic."""

    def test_video_to_full_text_creates_two_steps(self, pipeline_engine: PipelineEngine):
        """Test that video to full text creates video->audio->text pipeline."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.VIDEO,
            output_format=OutputFormat.FULL_TEXT,
        )
        assert len(pipeline.steps) == 2
        assert pipeline.steps[0].id == "video_to_audio"
        assert pipeline.steps[1].id == "audio_to_text"

    def test_video_to_audio_only_creates_one_step(self, pipeline_engine: PipelineEngine):
        """Test that video to audio only creates single step."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.VIDEO,
            output_format=OutputFormat.AUDIO_ONLY,
        )
        assert len(pipeline.steps) == 1
        assert pipeline.steps[0].id == "video_to_audio"

    def test_video_to_video_to_text_creates_two_steps(self, pipeline_engine: PipelineEngine):
        """Test that video_to_text format creates full pipeline."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.VIDEO,
            output_format=OutputFormat.VIDEO_TO_TEXT,
        )
        assert len(pipeline.steps) == 2
        assert pipeline.steps[0].id == "video_to_audio"
        assert pipeline.steps[1].id == "audio_to_text"

    def test_audio_to_full_text_creates_one_step(self, pipeline_engine: PipelineEngine):
        """Test that audio to full text creates single step."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.AUDIO,
            output_format=OutputFormat.FULL_TEXT,
        )
        assert len(pipeline.steps) == 1
        assert pipeline.steps[0].id == "audio_to_text"

    def test_audio_to_audio_to_text_creates_one_step(self, pipeline_engine: PipelineEngine):
        """Test that audio_to_text format creates single step."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.AUDIO,
            output_format=OutputFormat.AUDIO_TO_TEXT,
        )
        assert len(pipeline.steps) == 1
        assert pipeline.steps[0].id == "audio_to_text"

    def test_image_to_full_text_creates_one_step(self, pipeline_engine: PipelineEngine):
        """Test that image to full text creates OCR step."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.IMAGE,
            output_format=OutputFormat.FULL_TEXT,
        )
        assert len(pipeline.steps) == 1
        assert pipeline.steps[0].id == "image_ocr"

    def test_image_to_ocr_only_creates_one_step(self, pipeline_engine: PipelineEngine):
        """Test that OCR only creates single step."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.IMAGE,
            output_format=OutputFormat.OCR_ONLY,
        )
        assert len(pipeline.steps) == 1
        assert pipeline.steps[0].id == "image_ocr"

    def test_image_to_image_to_text_creates_one_step(self, pipeline_engine: PipelineEngine):
        """Test that image_to_text format creates OCR step."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.IMAGE,
            output_format=OutputFormat.IMAGE_TO_TEXT,
        )
        assert len(pipeline.steps) == 1
        assert pipeline.steps[0].id == "image_ocr"

    def test_pdf_to_full_text_creates_one_step(self, pipeline_engine: PipelineEngine):
        """Test that PDF to full text creates extraction step."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.PDF,
            output_format=OutputFormat.FULL_TEXT,
        )
        assert len(pipeline.steps) == 1
        assert pipeline.steps[0].id == "pdf_extract"

    def test_pdf_to_pdf_text_creates_one_step(self, pipeline_engine: PipelineEngine):
        """Test that pdf_text format creates extraction step."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.PDF,
            output_format=OutputFormat.PDF_TEXT,
        )
        assert len(pipeline.steps) == 1
        assert pipeline.steps[0].id == "pdf_extract"

    def test_invalid_format_for_video_returns_empty(self, pipeline_engine: PipelineEngine):
        """Test that invalid format for video returns no steps."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.VIDEO,
            output_format=OutputFormat.PDF_TEXT,
        )
        assert len(pipeline.steps) == 0

    def test_invalid_format_for_audio_returns_empty(self, pipeline_engine: PipelineEngine):
        """Test that invalid format for audio returns no steps."""
        pipeline = pipeline_engine.create_pipeline(
            input_type=FileType.AUDIO,
            output_format=OutputFormat.AUDIO_ONLY,
        )
        assert len(pipeline.steps) == 0

    def test_pipeline_preserves_output_format(self, pipeline_engine: PipelineEngine):
        """Test that pipeline preserves the output format."""
        for output_format in OutputFormat:
            pipeline = pipeline_engine.create_pipeline(
                input_type=FileType.VIDEO,
                output_format=output_format,
            )
            assert pipeline.output_format == output_format
