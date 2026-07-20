"""Unit tests for AudioConverter."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.converters.audio import AudioConverter, _EMPTY_AUDIO_MARKER
from src.converters.base import ConversionError, ValidationError
from src.models.enums import FileType


@pytest.fixture
def audio_converter():
    """Create AudioConverter instance."""
    AudioConverter._model = None
    AudioConverter._model_name = None
    return AudioConverter()


@pytest.fixture
def mock_audio_file(tmp_path):
    """Create a mock audio file."""
    audio_path = tmp_path / "test_audio.mp3"
    audio_path.write_bytes(b"fake audio content")
    return audio_path


@pytest.fixture
def mock_invalid_file(tmp_path):
    """Create an invalid file."""
    invalid_path = tmp_path / "test.txt"
    invalid_path.write_bytes(b"not an audio")
    return invalid_path


class TestAudioConverter:
    """Tests for AudioConverter."""

    def test_supported_input_types(self, audio_converter: AudioConverter):
        """Test that AudioConverter supports AUDIO type."""
        assert FileType.AUDIO in audio_converter.supported_input_types

    def test_supported_extensions(self, audio_converter: AudioConverter):
        """Test that AudioConverter supports common audio extensions."""
        assert ".mp3" in audio_converter.supported_extensions
        assert ".wav" in audio_converter.supported_extensions
        assert ".flac" in audio_converter.supported_extensions

    def test_can_convert_audio_file(self, audio_converter: AudioConverter, mock_audio_file: Path):
        """Test that AudioConverter can convert audio files."""
        assert audio_converter.can_convert(mock_audio_file) is True

    def test_cannot_convert_non_audio(self, audio_converter: AudioConverter, mock_invalid_file: Path):
        """Test that AudioConverter cannot convert non-audio files."""
        assert audio_converter.can_convert(mock_invalid_file) is False

    @pytest.mark.asyncio
    async def test_validate_valid_audio(self, audio_converter: AudioConverter, mock_audio_file: Path, tmp_path: Path):
        """Test validation of valid audio file."""
        wav_path = tmp_path / "valid.wav"
        wav_path.write_bytes(b"RIFF" + b"\x00" * 40)

        with patch.object(audio_converter, "_convert_to_wav", return_value=wav_path):
            result = await audio_converter.validate(mock_audio_file)
            assert result is True

    @pytest.mark.asyncio
    async def test_validate_invalid_file(self, audio_converter: AudioConverter, mock_invalid_file: Path):
        """Test validation of invalid file."""
        with pytest.raises(ValidationError):
            await audio_converter.validate(mock_invalid_file)

    @pytest.mark.asyncio
    async def test_get_metadata(self, audio_converter: AudioConverter, mock_audio_file: Path):
        """Test metadata extraction."""
        with patch("mutagen.File") as mock_mutagen:
            mock_mutagen.return_value = MagicMock(
                info=MagicMock(
                    length=120.5,
                    sample_rate=44100,
                    channels=2,
                    bitrate=128000,
                )
            )
            metadata = await audio_converter.get_metadata(mock_audio_file)

            assert metadata["duration"] == 120.5
            assert metadata["sample_rate"] == 44100
            assert metadata["channels"] == 2

    @pytest.mark.asyncio
    async def test_convert_audio_to_text_portuguese(
        self, audio_converter: AudioConverter, mock_audio_file: Path, tmp_path: Path
    ):
        """Test audio to text conversion in Portuguese."""
        output_path = tmp_path / "output.txt"
        wav_path = tmp_path / "test.wav"
        wav_path.write_bytes(b"RIFF")

        mock_segment = MagicMock(text=" Texto transcrito em português ")
        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([mock_segment], MagicMock())

        with patch.object(audio_converter, "_convert_to_wav", return_value=wav_path), patch.object(
            audio_converter, "_get_whisper_model", return_value=mock_model
        ):
            result = await audio_converter.convert(
                mock_audio_file,
                output_path,
                language="pt-BR",
            )

            assert result == output_path
            assert output_path.read_text(encoding="utf-8") == "Texto transcrito em português"
            call_kwargs = mock_model.transcribe.call_args.kwargs
            assert call_kwargs.get("language") == "pt"

    @pytest.mark.asyncio
    async def test_convert_creates_output_file(
        self, audio_converter: AudioConverter, mock_audio_file: Path, tmp_path: Path
    ):
        """Test that conversion creates output file."""
        output_path = tmp_path / "output.txt"
        wav_path = tmp_path / "test.wav"
        wav_path.write_bytes(b"RIFF")

        mock_segment = MagicMock(text="Transcribed text")
        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([mock_segment], MagicMock())

        with patch.object(audio_converter, "_convert_to_wav", return_value=wav_path), patch.object(
            audio_converter, "_get_whisper_model", return_value=mock_model
        ):
            await audio_converter.convert(mock_audio_file, output_path, language="pt")

            assert output_path.exists()
            assert output_path.read_text(encoding="utf-8") == "Transcribed text"

    @pytest.mark.asyncio
    async def test_convert_handles_recognition_error(
        self, audio_converter: AudioConverter, mock_audio_file: Path, tmp_path: Path
    ):
        """Test that conversion handles recognition errors."""
        output_path = tmp_path / "output.txt"
        wav_path = tmp_path / "test.wav"
        wav_path.write_bytes(b"RIFF")

        mock_model = MagicMock()
        mock_model.transcribe.side_effect = Exception("Recognition failed")

        with patch.object(audio_converter, "_convert_to_wav", return_value=wav_path), patch.object(
            audio_converter, "_get_whisper_model", return_value=mock_model
        ):
            with pytest.raises(ConversionError):
                await audio_converter.convert(mock_audio_file, output_path, language="pt")

    @pytest.mark.asyncio
    async def test_convert_always_uses_portuguese(
        self, audio_converter: AudioConverter, mock_audio_file: Path, tmp_path: Path
    ):
        """Test that converter always uses Portuguese."""
        output_path = tmp_path / "output.txt"
        wav_path = tmp_path / "test.wav"
        wav_path.write_bytes(b"RIFF")

        mock_segment = MagicMock(text="Texto")
        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([mock_segment], MagicMock())

        with patch.object(audio_converter, "_convert_to_wav", return_value=wav_path), patch.object(
            audio_converter, "_get_whisper_model", return_value=mock_model
        ):
            await audio_converter.convert(mock_audio_file, output_path)

            call_kwargs = mock_model.transcribe.call_args.kwargs
            assert call_kwargs.get("language") == "pt"

    @pytest.mark.asyncio
    async def test_convert_empty_audio_marker(
        self, audio_converter: AudioConverter, mock_audio_file: Path, tmp_path: Path
    ):
        """Test empty transcription returns controlled marker."""
        output_path = tmp_path / "output.txt"
        wav_path = tmp_path / "test.wav"
        wav_path.write_bytes(b"RIFF")

        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([], MagicMock())

        with patch.object(audio_converter, "_convert_to_wav", return_value=wav_path), patch.object(
            audio_converter, "_get_whisper_model", return_value=mock_model
        ):
            await audio_converter.convert(mock_audio_file, output_path)
            assert output_path.read_text(encoding="utf-8") == _EMPTY_AUDIO_MARKER

    def test_get_whisper_model_maps_network_errors(self, audio_converter: AudioConverter):
        """Test download/network failures become clear ConversionError."""
        with patch("faster_whisper.WhisperModel", side_effect=OSError("WinError 10060 timeout")):
            with pytest.raises(ConversionError) as exc_info:
                audio_converter._get_whisper_model()
            assert "baixar o modelo Whisper" in str(exc_info.value)
