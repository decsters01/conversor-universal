"""Unit tests for VideoConverter."""

import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from src.converters.video import VideoConverter
from src.converters.base import ConversionError, ValidationError
from src.models.enums import FileType


@pytest.fixture
def video_converter():
    """Create VideoConverter instance."""
    return VideoConverter()


@pytest.fixture
def mock_video_file(tmp_path):
    """Create a mock video file."""
    video_path = tmp_path / "test_video.mp4"
    video_path.write_bytes(b"fake video content")
    return video_path


@pytest.fixture
def mock_invalid_file(tmp_path):
    """Create an invalid file."""
    invalid_path = tmp_path / "test.txt"
    invalid_path.write_bytes(b"not a video")
    return invalid_path


class TestVideoConverter:
    """Tests for VideoConverter."""

    def test_supported_input_types(self, video_converter: VideoConverter):
        """Test that VideoConverter supports VIDEO type."""
        assert FileType.VIDEO in video_converter.supported_input_types

    def test_supported_extensions(self, video_converter: VideoConverter):
        """Test that VideoConverter supports common video extensions."""
        assert ".mp4" in video_converter.supported_extensions
        assert ".avi" in video_converter.supported_extensions
        assert ".mkv" in video_converter.supported_extensions

    def test_can_convert_video_file(self, video_converter: VideoConverter, mock_video_file: Path):
        """Test that VideoConverter can convert video files."""
        assert video_converter.can_convert(mock_video_file) is True

    def test_cannot_convert_non_video(self, video_converter: VideoConverter, mock_invalid_file: Path):
        """Test that VideoConverter cannot convert non-video files."""
        assert video_converter.can_convert(mock_invalid_file) is False

    @pytest.mark.asyncio
    async def test_validate_valid_video(self, video_converter: VideoConverter, mock_video_file: Path):
        """Test validation of valid video file."""
        with patch('ffmpeg.probe') as mock_probe:
            mock_probe.return_value = {
                'streams': [{'codec_type': 'video'}],
                'format': {'duration': '120.5'}
            }
            result = await video_converter.validate(mock_video_file)
            assert result is True

    @pytest.mark.asyncio
    async def test_validate_invalid_file(self, video_converter: VideoConverter, mock_invalid_file: Path):
        """Test validation of invalid file."""
        with pytest.raises(ValidationError):
            await video_converter.validate(mock_invalid_file)

    @pytest.mark.asyncio
    async def test_get_metadata(self, video_converter: VideoConverter, mock_video_file: Path):
        """Test metadata extraction."""
        with patch('ffmpeg.probe') as mock_probe:
            mock_probe.return_value = {
                'streams': [
                    {
                        'codec_type': 'video',
                        'width': 1920,
                        'height': 1080,
                        'r_frame_rate': '30/1'
                    },
                    {
                        'codec_type': 'audio',
                        'sample_rate': '44100',
                        'channels': 2
                    }
                ],
                'format': {
                    'duration': '120.5',
                    'bit_rate': '128000'
                }
            }
            metadata = await video_converter.get_metadata(mock_video_file)

            assert metadata['duration'] == 120.5
            assert metadata['width'] == 1920
            assert metadata['height'] == 1080
            assert metadata['sample_rate'] == 44100
            assert metadata['channels'] == 2

    @pytest.mark.asyncio
    async def test_convert_video_to_audio(
        self, video_converter: VideoConverter, mock_video_file: Path, tmp_path: Path
    ):
        """Test video to audio conversion."""
        output_path = tmp_path / "output.mp3"

        with patch('ffmpeg.input') as mock_input, \
             patch('ffmpeg.output') as mock_output, \
             patch('ffmpeg.run') as mock_run:
            mock_input.return_value = MagicMock()
            mock_output.return_value = MagicMock()

            result = await video_converter.convert(
                mock_video_file,
                output_path,
                output_format="audio"
            )

            assert result == output_path
            mock_input.assert_called_once()
            mock_run.assert_called_once()

    @pytest.mark.asyncio
    async def test_convert_video_to_text(
        self, video_converter: VideoConverter, mock_video_file: Path, tmp_path: Path
    ):
        """Test video to text conversion (pipeline)."""
        output_path = tmp_path / "output.txt"

        with patch('ffmpeg.input') as mock_input, \
             patch('ffmpeg.output') as mock_output, \
             patch('ffmpeg.run') as mock_run:
            mock_input.return_value = MagicMock()
            mock_output.return_value = MagicMock()

            result = await video_converter.convert(
                mock_video_file,
                output_path,
                output_format="text"
            )

            assert result == output_path

    @pytest.mark.asyncio
    async def test_convert_creates_output_directory(
        self, video_converter: VideoConverter, mock_video_file: Path, tmp_path: Path
    ):
        """Test that conversion creates output directory if needed."""
        output_dir = tmp_path / "new_dir"
        output_path = output_dir / "output.mp3"

        with patch('ffmpeg.input') as mock_input, \
             patch('ffmpeg.output') as mock_output, \
             patch('ffmpeg.run') as mock_run:
            mock_input.return_value = MagicMock()
            mock_output.return_value = MagicMock()

            await video_converter.convert(
                mock_video_file,
                output_path,
                output_format="audio"
            )

            assert output_dir.exists()

    @pytest.mark.asyncio
    async def test_convert_handles_ffmpeg_error(
        self, video_converter: VideoConverter, mock_video_file: Path, tmp_path: Path
    ):
        """Test that conversion handles FFmpeg errors."""
        output_path = tmp_path / "output.mp3"

        with patch('ffmpeg.input') as mock_input:
            mock_input.side_effect = Exception("FFmpeg error")

            with pytest.raises(ConversionError):
                await video_converter.convert(
                    mock_video_file,
                    output_path,
                    output_format="audio"
                )
