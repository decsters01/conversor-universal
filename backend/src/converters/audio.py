"""Audio converter for the Conversor Universal application."""

from __future__ import annotations

import asyncio
import logging
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Optional
from uuid import uuid4

from .base import BaseConverter, ConversionError, MetadataError, ValidationError
from ..models.enums import FileType

logger = logging.getLogger(__name__)

# Whisper uses ISO language codes (pt), not BCP-47 (pt-BR)
_DEFAULT_WHISPER_MODEL = "tiny"
_DEFAULT_WHISPER_LANGUAGE = "pt"
_EMPTY_AUDIO_MARKER = "[Áudio não compreendido]"


def _normalize_language(language: Optional[str]) -> str:
    """Normalize language to Whisper ISO code (always Portuguese for this app)."""
    if not language:
        return _DEFAULT_WHISPER_LANGUAGE
    normalized = language.strip().lower().replace("_", "-")
    if normalized.startswith("pt"):
        return "pt"
    return _DEFAULT_WHISPER_LANGUAGE


class AudioConverter(BaseConverter):
    """Converter for audio files using local Whisper (faster-whisper)."""

    _model = None
    _model_name: Optional[str] = None

    def __init__(self):
        """Initialize audio converter."""
        super().__init__()
        self._supported_input_types = [FileType.AUDIO]
        self._supported_extensions = [
            ".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a", ".opus"
        ]
        self._default_language = _DEFAULT_WHISPER_LANGUAGE
        self._whisper_model_name = os.getenv("WHISPER_MODEL", _DEFAULT_WHISPER_MODEL).strip() or _DEFAULT_WHISPER_MODEL

    async def validate(self, file_path: Path) -> bool:
        """Validate if the file is a valid audio."""
        if not file_path.exists():
            raise ValidationError(f"File not found: {file_path}", file_path)

        if not self.can_convert(file_path):
            raise ValidationError(
                f"Unsupported audio format: {file_path.suffix}",
                file_path
            )

        try:
            wav_path = self._convert_to_wav(file_path)
            try:
                if not wav_path.exists() or wav_path.stat().st_size == 0:
                    raise ValidationError("Invalid audio file: empty output", file_path)
                return True
            finally:
                if wav_path != file_path and wav_path.exists():
                    wav_path.unlink()
        except ConversionError as e:
            raise ValidationError(f"Invalid audio file: {e}", file_path) from e
        except Exception as e:
            raise ValidationError(f"Invalid audio file: {e}", file_path) from e

    async def get_metadata(self, file_path: Path) -> dict:
        """Extract metadata from audio file."""
        try:
            try:
                import mutagen
                audio = mutagen.File(str(file_path))
                if audio and audio.info:
                    return {
                        "duration": audio.info.length,
                        "sample_rate": getattr(audio.info, "sample_rate", 0),
                        "channels": getattr(audio.info, "channels", 0),
                        "bitrate": getattr(audio.info, "bitrate", 0) or 0,
                    }
            except ImportError:
                pass

            probe = await asyncio.to_thread(self._probe_with_ffmpeg, file_path)
            return probe

        except Exception as e:
            raise MetadataError(f"Failed to extract metadata: {e}", file_path) from e

    def _probe_with_ffmpeg(self, file_path: Path) -> dict:
        """Probe audio metadata via ffprobe-compatible ffmpeg-python."""
        import ffmpeg

        info = ffmpeg.probe(str(file_path))
        format_info = info.get("format", {})
        streams = info.get("streams", [])
        audio_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})

        return {
            "duration": float(format_info.get("duration", 0) or 0),
            "sample_rate": int(audio_stream.get("sample_rate", 0) or 0),
            "channels": int(audio_stream.get("channels", 0) or 0),
            "bitrate": int(format_info.get("bit_rate", 0) or 0),
        }

    def _convert_to_wav(self, input_path: Path) -> Path:
        """Convert audio file to WAV format using FFmpeg."""
        if input_path.suffix.lower() in [".wav", ".aiff", ".aif", ".flac"]:
            return input_path

        temp_wav = Path(tempfile.gettempdir()) / f"whisper_{uuid4().hex}.wav"
        try:
            subprocess.run(
                [
                    "ffmpeg",
                    "-i",
                    str(input_path),
                    "-acodec",
                    "pcm_s16le",
                    "-ar",
                    "16000",
                    "-ac",
                    "1",
                    str(temp_wav),
                    "-y",
                ],
                capture_output=True,
                check=True,
            )
            return temp_wav
        except FileNotFoundError as e:
            raise ConversionError(
                "FFmpeg não encontrado. Instale o FFmpeg e adicione-o ao PATH."
            ) from e
        except subprocess.CalledProcessError as e:
            raise ConversionError(f"Falha ao converter áudio para WAV: {e}") from e

    def _get_whisper_model(self):
        """Load (and cache) the Whisper model. Downloads tiny on first use."""
        model_name = self._whisper_model_name
        if AudioConverter._model is not None and AudioConverter._model_name == model_name:
            return AudioConverter._model

        try:
            from faster_whisper import WhisperModel
        except ImportError as e:
            raise ConversionError(
                "Pacote faster-whisper não instalado. Execute: pip install faster-whisper"
            ) from e

        try:
            download_root = os.getenv("WHISPER_DOWNLOAD_ROOT", "").strip() or None
            logger.info(
                "Carregando modelo Whisper '%s' (CPU int8)%s...",
                model_name,
                f" download_root={download_root}" if download_root else "",
            )
            model_kwargs = {"device": "cpu", "compute_type": "int8"}
            if download_root:
                model_kwargs["download_root"] = download_root
            model = WhisperModel(model_name, **model_kwargs)
            AudioConverter._model = model
            AudioConverter._model_name = model_name
            return model
        except Exception as e:
            message = str(e).lower()
            if any(
                token in message
                for token in ("10060", "timed out", "timeout", "connection", "network", "resolve", "huggingface")
            ):
                raise ConversionError(
                    "Falha ao baixar o modelo Whisper. Verifique a internet na primeira execução "
                    f"(modelo '{model_name}', ~75 MB) e tente novamente."
                ) from e
            raise ConversionError(
                f"Falha ao carregar o modelo Whisper '{model_name}': {e}"
            ) from e

    async def convert(
        self,
        input_path: Path,
        output_path: Path,
        language: Optional[str] = None,
        **kwargs
    ) -> Path:
        """Convert audio to text using local Whisper."""
        language = _normalize_language(language)

        try:
            self._ensure_directory(output_path)
            text = await self._transcribe_audio(input_path, language)
            output_path.write_text(text, encoding="utf-8")
            return output_path

        except ConversionError:
            raise
        except Exception as e:
            raise ConversionError(f"Falha na conversão de áudio: {e}", input_path) from e

    async def _transcribe_audio(self, input_path: Path, language: str) -> str:
        """Transcribe audio file to text."""
        try:
            return await asyncio.to_thread(self._recognize_audio, input_path, language)
        except ConversionError:
            raise
        except Exception as e:
            raise ConversionError(f"Falha na transcrição: {e}", input_path) from e

    def _recognize_audio(self, input_path: Path, language: str) -> str:
        """Synchronous local Whisper recognition."""
        wav_path = self._convert_to_wav(input_path)
        temp_wav = wav_path if wav_path != input_path else None

        try:
            model = self._get_whisper_model()
            segments, _info = model.transcribe(
                str(wav_path),
                language=language,
                beam_size=1,
                vad_filter=True,
            )
            parts = [segment.text.strip() for segment in segments if segment.text and segment.text.strip()]
            if not parts:
                return _EMPTY_AUDIO_MARKER
            return " ".join(parts)
        except ConversionError:
            raise
        except Exception as e:
            message = str(e)
            if "10060" in message or "timed out" in message.lower():
                raise ConversionError(
                    "Falha de rede ao preparar o modelo Whisper. "
                    "Na primeira execução é necessário baixar o modelo 'tiny' (~75 MB)."
                ) from e
            raise ConversionError(f"Falha na transcrição: {e}") from e
        finally:
            if temp_wav and temp_wav.exists():
                temp_wav.unlink()

    async def convert_chunk(
        self,
        input_path: Path,
        output_path: Path,
        start_time: float,
        duration: float,
        language: Optional[str] = None,
    ) -> str:
        """Convert a chunk of audio to text."""
        language = _normalize_language(language)
        wav_path = self._convert_to_wav(input_path)
        temp_wav = wav_path if wav_path != input_path else None
        chunk_path = Path(tempfile.gettempdir()) / f"whisper_chunk_{uuid4().hex}.wav"

        try:
            subprocess.run(
                [
                    "ffmpeg",
                    "-ss",
                    str(start_time),
                    "-t",
                    str(duration),
                    "-i",
                    str(wav_path),
                    "-acodec",
                    "pcm_s16le",
                    "-ar",
                    "16000",
                    "-ac",
                    "1",
                    str(chunk_path),
                    "-y",
                ],
                capture_output=True,
                check=True,
            )

            text = await asyncio.to_thread(self._recognize_audio, chunk_path, language)
            if text == _EMPTY_AUDIO_MARKER:
                return ""
            return text
        except Exception as e:
            raise ConversionError(f"Falha na transcrição do trecho: {e}", input_path) from e
        finally:
            if temp_wav and temp_wav.exists():
                temp_wav.unlink()
            if chunk_path.exists():
                chunk_path.unlink()
