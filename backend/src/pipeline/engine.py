"""Pipeline engine for the Conversor Universal application."""

import asyncio
from pathlib import Path
from typing import Callable, Dict, List, Optional
from uuid import UUID, uuid4

from ..converters.audio import AudioConverter
from ..converters.base import BaseConverter, ConversionError
from ..converters.image import ImageConverter
from ..converters.pdf import PdfConverter
from ..converters.video import VideoConverter
from ..models.enums import FileType, OutputFormat
from ..models.pipeline import PipelineConfig, PipelineProgress, PipelineResult, PipelineStep


class PipelineEngine:
    """Engine for executing conversion pipelines."""

    def __init__(self):
        """Initialize pipeline engine."""
        self._converters: Dict[FileType, BaseConverter] = {
            FileType.VIDEO: VideoConverter(),
            FileType.AUDIO: AudioConverter(),
            FileType.IMAGE: ImageConverter(),
            FileType.PDF: PdfConverter(),
        }

    def create_pipeline(
        self,
        input_type: FileType,
        output_format: OutputFormat,
    ) -> PipelineConfig:
        """
        Create a conversion pipeline based on input type and desired output.

        Args:
            input_type: Type of input file
            output_format: Desired output format

        Returns:
            PipelineConfig with ordered steps
        """
        steps = self._get_pipeline_steps(input_type, output_format)

        # Validate that pipeline has steps
        if not steps:
            supported = self._get_supported_formats(input_type)
            raise ConversionError(
                f"Conversão de {input_type.value} para {output_format.value} não é suportada. "
                f"Formatos suportados para {input_type.value}: {', '.join(supported)}"
            )

        return PipelineConfig(
            id=uuid4(),
            name=f"{input_type.value}_to_{output_format.value}",
            description=f"Convert {input_type.value} to {output_format.value}",
            input_type=input_type,
            output_format=output_format,
            steps=steps,
        )

    def _get_pipeline_steps(
        self,
        input_type: FileType,
        output_format: OutputFormat,
    ) -> List[PipelineStep]:
        """
        Get pipeline steps for the given conversion.

        Args:
            input_type: Type of input file
            output_format: Desired output format

        Returns:
            List of PipelineStep objects
        """
        steps = []

        # Video conversions
        if input_type == FileType.VIDEO:
            if output_format == OutputFormat.AUDIO_ONLY:
                steps.append(PipelineStep(
                    id="video_to_audio",
                    name="Extrair Áudio do Vídeo",
                    input_type=FileType.VIDEO,
                    output_type=FileType.AUDIO,
                    converter="video",
                ))
            elif output_format == OutputFormat.VIDEO_TO_AUDIO:
                steps.append(PipelineStep(
                    id="video_to_audio",
                    name="Extrair Áudio do Vídeo",
                    input_type=FileType.VIDEO,
                    output_type=FileType.AUDIO,
                    converter="video",
                ))
            elif output_format in [OutputFormat.FULL_TEXT, OutputFormat.VIDEO_TO_TEXT]:
                steps.append(PipelineStep(
                    id="video_to_audio",
                    name="Extrair Áudio do Vídeo",
                    input_type=FileType.VIDEO,
                    output_type=FileType.AUDIO,
                    converter="video",
                ))
                steps.append(PipelineStep(
                    id="audio_to_text",
                    name="Transcrever Áudio para Texto",
                    input_type=FileType.AUDIO,
                    output_type=FileType.PDF,  # Using PDF as text indicator
                    converter="audio",
                ))

        # Audio conversions
        elif input_type == FileType.AUDIO:
            if output_format in [OutputFormat.FULL_TEXT, OutputFormat.AUDIO_TO_TEXT]:
                steps.append(PipelineStep(
                    id="audio_to_text",
                    name="Transcrever Áudio para Texto",
                    input_type=FileType.AUDIO,
                    output_type=FileType.PDF,  # Using PDF as text indicator
                    converter="audio",
                ))

        # Image conversions
        elif input_type == FileType.IMAGE:
            if output_format in [OutputFormat.FULL_TEXT, OutputFormat.OCR_ONLY, OutputFormat.IMAGE_TO_TEXT]:
                steps.append(PipelineStep(
                    id="image_ocr",
                    name="Extrair Texto da Imagem (OCR)",
                    input_type=FileType.IMAGE,
                    output_type=FileType.PDF,  # Using PDF as text indicator
                    converter="image",
                ))

        # PDF conversions
        elif input_type == FileType.PDF:
            if output_format in [OutputFormat.FULL_TEXT, OutputFormat.PDF_TEXT]:
                steps.append(PipelineStep(
                    id="pdf_extract",
                    name="Extrair Texto do PDF",
                    input_type=FileType.PDF,
                    output_type=FileType.PDF,
                    converter="pdf",
                ))

        return steps

    def _get_supported_formats(self, input_type: FileType) -> list[str]:
        """Get supported output formats for an input type."""
        formats = []
        for fmt in OutputFormat:
            steps = self._get_pipeline_steps(input_type, fmt)
            if steps:
                formats.append(fmt.value)
        return formats

    async def execute_pipeline(
        self,
        pipeline: PipelineConfig,
        input_path: Path,
        output_dir: Path,
        converters: Optional[Dict[FileType, BaseConverter]] = None,
        progress_callback: Optional[Callable[[float, str], None]] = None,
    ) -> PipelineResult:
        """
        Execute a conversion pipeline.

        Args:
            pipeline: Pipeline configuration
            input_path: Path to the input file
            output_dir: Directory for output files
            converters: Optional custom converters
            progress_callback: Optional callback for progress updates

        Returns:
            PipelineResult with execution details
        """
        # Use custom converters or defaults
        conv = converters or self._converters

        # Create output directory
        output_dir.mkdir(parents=True, exist_ok=True)

        # Track execution
        start_time = asyncio.get_event_loop().time()
        current_path = input_path
        steps_completed = 0
        error_message = None

        try:
            for step_num, step in enumerate(pipeline.steps, 1):
                # Update step status
                step.status = "running"

                # Report progress
                if progress_callback:
                    progress = (step_num - 1) / len(pipeline.steps)
                    await progress_callback(progress, step.name)

                try:
                    # Get converter for this step
                    converter = conv.get(step.input_type)
                    if not converter:
                        raise ConversionError(
                            f"No converter for {step.input_type}"
                        )

                    # Determine output path
                    if step_num == len(pipeline.steps):
                        # Last step - use final output path
                        if "text" in step.id or step.output_type == FileType.PDF:
                            output_ext = ".txt"
                        elif step.output_type == FileType.AUDIO:
                            output_ext = ".mp3"
                        else:
                            output_ext = current_path.suffix
                        step_output = output_dir / f"{input_path.stem}{output_ext}"
                    else:
                        # Intermediate step - use temp directory
                        from ..utils.helpers import get_temp_directory
                        temp_dir = get_temp_directory()
                        output_ext = ".mp3" if step.output_type == FileType.AUDIO else ".txt"
                        step_output = temp_dir / f"{input_path.stem}_{step.id}{output_ext}"

                    # Execute conversion
                    current_path = await converter.convert(
                        current_path,
                        step_output,
                        output_format="text" if "text" in step.id else "audio",
                    )

                    # Update step status
                    step.status = "completed"
                    steps_completed += 1

                except Exception as e:
                    step.status = "failed"
                    step.error = str(e)
                    error_message = str(e)
                    break

            # Calculate total time
            end_time = asyncio.get_event_loop().time()
            processing_time = end_time - start_time

            # Report completion
            if progress_callback:
                await progress_callback(1.0, "Concluído")

            return PipelineResult(
                pipeline_id=pipeline.id,
                input_file=str(input_path),
                output_file=str(current_path),
                output_format=pipeline.output_format.value,
                steps_completed=steps_completed,
                total_steps=len(pipeline.steps),
                processing_time=processing_time,
                status="completed" if error_message is None else "failed",
                error=error_message,
            )

        except Exception as e:
            return PipelineResult(
                pipeline_id=pipeline.id,
                input_file=str(input_path),
                output_file="",
                output_format=pipeline.output_format.value,
                steps_completed=steps_completed,
                total_steps=len(pipeline.steps),
                processing_time=0,
                status="failed",
                error=str(e),
            )

    def get_converter(self, file_type: FileType) -> Optional[BaseConverter]:
        """
        Get converter for a file type.

        Args:
            file_type: Type of file

        Returns:
            Converter instance or None
        """
        return self._converters.get(file_type)

    def register_converter(
        self,
        file_type: FileType,
        converter: BaseConverter
    ) -> None:
        """
        Register a custom converter.

        Args:
            file_type: Type of file
            converter: Converter instance
        """
        self._converters[file_type] = converter
