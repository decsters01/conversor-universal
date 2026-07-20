"""Video converter for the Conversor Universal application."""

import asyncio
from pathlib import Path
from typing import Optional

import ffmpeg

from .base import BaseConverter, ConversionError, MetadataError, ValidationError
from ..models.enums import FileType
from ..utils.helpers import get_temp_directory


class VideoConverter(BaseConverter):
    """Converter for video files using FFmpeg."""

    def __init__(self):
        """Initialize video converter."""
        super().__init__()
        self._supported_input_types = [FileType.VIDEO]
        self._supported_extensions = [
            ".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v"
        ]

    async def validate(self, file_path: Path) -> bool:
        """
        Validate if the file is a valid video.

        Args:
            file_path: Path to the video file

        Returns:
            True if file is valid

        Raises:
            ValidationError: If file is not a valid video
        """
        if not file_path.exists():
            raise ValidationError(f"File not found: {file_path}", file_path)

        if not self.can_convert(file_path):
            raise ValidationError(
                f"Unsupported video format: {file_path.suffix}",
                file_path
            )

        try:
            # Try to probe the video file
            probe = ffmpeg.probe(str(file_path))
            streams = probe.get("streams", [])

            # Check if there's a video stream
            has_video = any(s.get("codec_type") == "video" for s in streams)
            if not has_video:
                raise ValidationError("No video stream found", file_path)

            return True

        except ffmpeg.Error as e:
            raise ValidationError(f"Invalid video file: {e}", file_path)
        except Exception as e:
            raise ValidationError(f"Validation error: {e}", file_path)

    async def get_metadata(self, file_path: Path) -> dict:
        """
        Extract metadata from video file.

        Args:
            file_path: Path to the video file

        Returns:
            Dictionary containing video metadata

        Raises:
            MetadataError: If metadata extraction fails
        """
        try:
            probe = ffmpeg.probe(str(file_path))
            streams = probe.get("streams", [])
            format_info = probe.get("format", {})

            metadata = {
                "duration": float(format_info.get("duration", 0)),
                "bitrate": int(format_info.get("bit_rate", 0)),
            }

            # Extract video stream info
            for stream in streams:
                if stream.get("codec_type") == "video":
                    metadata["width"] = int(stream.get("width", 0))
                    metadata["height"] = int(stream.get("height", 0))
                    # Parse frame rate
                    fps_str = stream.get("r_frame_rate", "0/1")
                    if "/" in fps_str:
                        num, den = fps_str.split("/")
                        metadata["fps"] = float(num) / float(den) if float(den) > 0 else 0

                elif stream.get("codec_type") == "audio":
                    metadata["sample_rate"] = int(stream.get("sample_rate", 0))
                    metadata["channels"] = int(stream.get("channels", 0))

            return metadata

        except Exception as e:
            raise MetadataError(f"Failed to extract metadata: {e}", file_path)

    async def convert(
        self,
        input_path: Path,
        output_path: Path,
        output_format: str = "audio",
        **kwargs
    ) -> Path:
        """
        Convert video to specified format.

        Args:
            input_path: Path to the input video
            output_path: Path where the output should be saved
            output_format: Desired output format (audio or text)
            **kwargs: Additional parameters

        Returns:
            Path to the converted file

        Raises:
            ConversionError: If conversion fails
        """
        try:
            # Ensure output directory exists
            self._ensure_directory(output_path)

            if output_format == "audio":
                return await self._extract_audio(input_path, output_path)
            elif output_format == "text":
                return await self._convert_to_text(input_path, output_path, **kwargs)
            else:
                raise ConversionError(f"Unsupported output format: {output_format}")

        except ConversionError:
            raise
        except Exception as e:
            raise ConversionError(f"Video conversion failed: {e}", input_path)

    async def _extract_audio(self, input_path: Path, output_path: Path) -> Path:
        """
        Extract audio from video file.

        Args:
            input_path: Path to the input video
            output_path: Path where the audio should be saved

        Returns:
            Path to the audio file
        """
        import logging
        logger = logging.getLogger(__name__)

        try:
            logger.info(f"Extracting audio from {input_path} to {output_path}")

            # Ensure output directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)

            # Use FFmpeg to extract audio
            stream = ffmpeg.input(str(input_path))
            stream = ffmpeg.output(
                stream,
                str(output_path),
                acodec="libmp3lame",
                q="2"  # High quality
            )

            # Run FFmpeg in a thread pool
            logger.info("Running FFmpeg...")
            await asyncio.to_thread(
                ffmpeg.run,
                stream,
                overwrite_output=True,
                quiet=True
            )

            # Verify file was created
            if output_path.exists():
                logger.info(f"Audio file created: {output_path} ({output_path.stat().st_size} bytes)")
            else:
                logger.error(f"Audio file NOT created at {output_path}")

            return output_path

        except ffmpeg.Error as e:
            logger.error(f"FFmpeg error: {e}")
            raise ConversionError(f"Audio extraction failed: {e}", input_path)
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            raise ConversionError(f"Audio extraction failed: {e}", input_path)

    async def _convert_to_text(
        self,
        input_path: Path,
        output_path: Path,
        language: str = "pt-BR",
        **kwargs
    ) -> Path:
        """
        Convert video to text (extract audio then transcribe).

        Args:
            input_path: Path to the input video
            output_path: Path where the text should be saved
            language: Language for transcription (default: pt-BR)

        Returns:
            Path to the text file
        """
        # Create temporary file for audio
        temp_dir = get_temp_directory()
        temp_audio = temp_dir / f"{input_path.stem}_temp.mp3"

        try:
            # Step 1: Extract audio
            await self._extract_audio(input_path, temp_audio)

            # Step 2: Transcribe audio
            from .audio import AudioConverter
            audio_converter = AudioConverter()

            result = await audio_converter.convert(
                temp_audio,
                output_path,
                language=language
            )

            return result

        finally:
            # Clean up temporary audio file
            if temp_audio.exists():
                temp_audio.unlink()
