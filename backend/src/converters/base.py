"""Base converter interface for the Conversor Universal application."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from ..models.enums import FileType


class BaseConverter(ABC):
    """Abstract base class for file converters."""

    def __init__(self):
        """Initialize the converter."""
        self._supported_input_types: list[FileType] = []
        self._supported_extensions: list[str] = []

    @property
    def supported_input_types(self) -> list[FileType]:
        """Return list of supported input file types."""
        return self._supported_input_types

    @property
    def supported_extensions(self) -> list[str]:
        """Return list of supported file extensions."""
        return self._supported_extensions

    @abstractmethod
    async def convert(
        self,
        input_path: Path,
        output_path: Path,
        output_format: str = "text",
        **kwargs
    ) -> Path:
        """
        Convert a file to the specified output format.

        Args:
            input_path: Path to the input file
            output_path: Path where the output should be saved
            output_format: Desired output format (text, audio, etc.)
            **kwargs: Additional converter-specific parameters

        Returns:
            Path to the converted file

        Raises:
            ConversionError: If conversion fails
        """
        pass

    @abstractmethod
    async def validate(self, file_path: Path) -> bool:
        """
        Validate if the file can be converted.

        Args:
            file_path: Path to the file to validate

        Returns:
            True if file is valid for conversion
        """
        pass

    @abstractmethod
    async def get_metadata(self, file_path: Path) -> dict:
        """
        Extract metadata from the file.

        Args:
            file_path: Path to the file

        Returns:
            Dictionary containing file metadata
        """
        pass

    def can_convert(self, file_path: Path) -> bool:
        """
        Check if this converter can handle the given file.

        Args:
            file_path: Path to the file

        Returns:
            True if this converter can convert the file
        """
        extension = file_path.suffix.lower()
        return extension in self._supported_extensions

    @staticmethod
    def _ensure_directory(path: Path) -> Path:
        """Ensure the parent directory exists."""
        path.parent.mkdir(parents=True, exist_ok=True)
        return path


class ConverterError(Exception):
    """Base exception for converter errors."""

    def __init__(self, message: str, file_path: Optional[Path] = None):
        self.message = message
        self.file_path = file_path
        super().__init__(self.message)


class ConversionError(ConverterError):
    """Exception raised when conversion fails."""
    pass


class ValidationError(ConverterError):
    """Exception raised when file validation fails."""
    pass


class MetadataError(ConverterError):
    """Exception raised when metadata extraction fails."""
    pass
