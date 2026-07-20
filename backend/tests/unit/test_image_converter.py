"""Unit tests for ImageConverter."""

import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from src.converters.image import ImageConverter
from src.converters.base import ConversionError, ValidationError
from src.models.enums import FileType


@pytest.fixture
def image_converter():
    """Create ImageConverter instance."""
    return ImageConverter()


@pytest.fixture
def mock_image_file(tmp_path):
    """Create a mock image file."""
    image_path = tmp_path / "test_image.jpg"
    image_path.write_bytes(b"fake image content")
    return image_path


@pytest.fixture
def mock_invalid_file(tmp_path):
    """Create an invalid file."""
    invalid_path = tmp_path / "test.txt"
    invalid_path.write_bytes(b"not an image")
    return invalid_path


class TestImageConverter:
    """Tests for ImageConverter."""

    def test_supported_input_types(self, image_converter: ImageConverter):
        """Test that ImageConverter supports IMAGE type."""
        assert FileType.IMAGE in image_converter.supported_input_types

    def test_supported_extensions(self, image_converter: ImageConverter):
        """Test that ImageConverter supports common image extensions."""
        assert ".jpg" in image_converter.supported_extensions
        assert ".jpeg" in image_converter.supported_extensions
        assert ".png" in image_converter.supported_extensions
        assert ".gif" in image_converter.supported_extensions

    def test_can_convert_image_file(self, image_converter: ImageConverter, mock_image_file: Path):
        """Test that ImageConverter can convert image files."""
        assert image_converter.can_convert(mock_image_file) is True

    def test_cannot_convert_non_image(self, image_converter: ImageConverter, mock_invalid_file: Path):
        """Test that ImageConverter cannot convert non-image files."""
        assert image_converter.can_convert(mock_invalid_file) is False

    @pytest.mark.asyncio
    async def test_validate_valid_image(self, image_converter: ImageConverter, mock_image_file: Path):
        """Test validation of valid image file."""
        with patch('PIL.Image.open') as mock_open:
            mock_open.return_value = MagicMock()
            result = await image_converter.validate(mock_image_file)
            assert result is True

    @pytest.mark.asyncio
    async def test_validate_invalid_file(self, image_converter: ImageConverter, mock_invalid_file: Path):
        """Test validation of invalid file."""
        with pytest.raises(ValidationError):
            await image_converter.validate(mock_invalid_file)

    @pytest.mark.asyncio
    async def test_get_metadata(self, image_converter: ImageConverter, mock_image_file: Path):
        """Test metadata extraction."""
        with patch('PIL.Image.open') as mock_open:
            mock_image = MagicMock()
            mock_image.size = (1920, 1080)
            mock_image.format = 'JPEG'
            mock_open.return_value = mock_image

            metadata = await image_converter.get_metadata(mock_image_file)

            assert metadata['width'] == 1920
            assert metadata['height'] == 1080
            assert metadata['format'] == 'JPEG'

    @pytest.mark.asyncio
    async def test_convert_image_to_text_easyocr(
        self, image_converter: ImageConverter, mock_image_file: Path, tmp_path: Path
    ):
        """Test image to text conversion using EasyOCR."""
        output_path = tmp_path / "output.txt"

        with patch('easyocr.Reader') as mock_reader_class:
            mock_reader = MagicMock()
            mock_reader_class.return_value = mock_reader
            mock_reader.readtext.return_value = [
                ([[0, 0], [100, 0], [100, 50], [0, 50]], 'Texto extraído', 0.95)
            ]

            result = await image_converter.convert(
                mock_image_file,
                output_path,
                ocr_engine="easyocr"
            )

            assert result == output_path
            assert output_path.exists()

    @pytest.mark.asyncio
    async def test_convert_image_to_text_tesseract(
        self, image_converter: ImageConverter, mock_image_file: Path, tmp_path: Path
    ):
        """Test image to text conversion using Tesseract."""
        output_path = tmp_path / "output.txt"

        with patch('pytesseract.image_to_string') as mock_tesseract:
            mock_tesseract.return_value = "Texto extraído via Tesseract"

            result = await image_converter.convert(
                mock_image_file,
                output_path,
                ocr_engine="tesseract"
            )

            assert result == output_path
            assert output_path.exists()

    @pytest.mark.asyncio
    async def test_convert_creates_output_directory(
        self, image_converter: ImageConverter, mock_image_file: Path, tmp_path: Path
    ):
        """Test that conversion creates output directory if needed."""
        output_dir = tmp_path / "new_dir"
        output_path = output_dir / "output.txt"

        with patch('easyocr.Reader') as mock_reader_class:
            mock_reader = MagicMock()
            mock_reader_class.return_value = mock_reader
            mock_reader.readtext.return_value = [
                ([[0, 0], [100, 0], [100, 50], [0, 50]], 'Texto', 0.95)
            ]

            await image_converter.convert(
                mock_image_file,
                output_path,
                ocr_engine="easyocr"
            )

            assert output_dir.exists()

    @pytest.mark.asyncio
    async def test_convert_handles_ocr_error(
        self, image_converter: ImageConverter, mock_image_file: Path, tmp_path: Path
    ):
        """Test that conversion handles OCR errors."""
        output_path = tmp_path / "output.txt"

        with patch('easyocr.Reader') as mock_reader_class:
            mock_reader_class.side_effect = Exception("OCR failed")

            with pytest.raises(ConversionError):
                await image_converter.convert(
                    mock_image_file,
                    output_path,
                    ocr_engine="easyocr"
                )

    @pytest.mark.asyncio
    async def test_convert_multiple_text_regions(
        self, image_converter: ImageConverter, mock_image_file: Path, tmp_path: Path
    ):
        """Test conversion with multiple text regions."""
        output_path = tmp_path / "output.txt"

        with patch('easyocr.Reader') as mock_reader_class:
            mock_reader = MagicMock()
            mock_reader_class.return_value = mock_reader
            mock_reader.readtext.return_value = [
                ([[0, 0], [100, 0], [100, 50], [0, 50]], 'Primeira linha', 0.95),
                ([[0, 60], [100, 60], [100, 110], [0, 110]], 'Segunda linha', 0.90)
            ]

            await image_converter.convert(
                mock_image_file,
                output_path,
                ocr_engine="easyocr"
            )

            content = output_path.read_text()
            assert 'Primeira linha' in content
            assert 'Segunda linha' in content
