"""Unit tests for PdfConverter."""

import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from src.converters.pdf import PdfConverter
from src.converters.base import ConversionError, ValidationError
from src.models.enums import FileType


@pytest.fixture
def pdf_converter():
    """Create PdfConverter instance."""
    return PdfConverter()


@pytest.fixture
def mock_pdf_file(tmp_path):
    """Create a mock PDF file."""
    pdf_path = tmp_path / "test_document.pdf"
    pdf_path.write_bytes(b"fake pdf content")
    return pdf_path


@pytest.fixture
def mock_invalid_file(tmp_path):
    """Create an invalid file."""
    invalid_path = tmp_path / "test.txt"
    invalid_path.write_bytes(b"not a pdf")
    return invalid_path


class TestPdfConverter:
    """Tests for PdfConverter."""

    def test_supported_input_types(self, pdf_converter: PdfConverter):
        """Test that PdfConverter supports PDF type."""
        assert FileType.PDF in pdf_converter.supported_input_types

    def test_supported_extensions(self, pdf_converter: PdfConverter):
        """Test that PdfConverter supports PDF extension."""
        assert ".pdf" in pdf_converter.supported_extensions

    def test_can_convert_pdf_file(self, pdf_converter: PdfConverter, mock_pdf_file: Path):
        """Test that PdfConverter can convert PDF files."""
        assert pdf_converter.can_convert(mock_pdf_file) is True

    def test_cannot_convert_non_pdf(self, pdf_converter: PdfConverter, mock_invalid_file: Path):
        """Test that PdfConverter cannot convert non-PDF files."""
        assert pdf_converter.can_convert(mock_invalid_file) is False

    @pytest.mark.asyncio
    async def test_validate_valid_pdf(self, pdf_converter: PdfConverter, mock_pdf_file: Path):
        """Test validation of valid PDF file."""
        with patch('pdfplumber.open') as mock_open:
            mock_pdf = MagicMock()
            mock_pdf.pages = [MagicMock()]
            mock_open.return_value.__enter__ = MagicMock(return_value=mock_pdf)
            mock_open.return_value.__exit__ = MagicMock()

            result = await pdf_converter.validate(mock_pdf_file)
            assert result is True

    @pytest.mark.asyncio
    async def test_validate_invalid_file(self, pdf_converter: PdfConverter, mock_invalid_file: Path):
        """Test validation of invalid file."""
        with pytest.raises(ValidationError):
            await pdf_converter.validate(mock_invalid_file)

    @pytest.mark.asyncio
    async def test_get_metadata(self, pdf_converter: PdfConverter, mock_pdf_file: Path):
        """Test metadata extraction."""
        with patch('pdfplumber.open') as mock_open:
            mock_pdf = MagicMock()
            mock_pdf.pages = [MagicMock(), MagicMock(), MagicMock()]
            mock_open.return_value.__enter__ = MagicMock(return_value=mock_pdf)
            mock_open.return_value.__exit__ = MagicMock()

            metadata = await pdf_converter.get_metadata(mock_pdf_file)

            assert metadata['page_count'] == 3

    @pytest.mark.asyncio
    async def test_convert_pdf_to_text(
        self, pdf_converter: PdfConverter, mock_pdf_file: Path, tmp_path: Path
    ):
        """Test PDF to text conversion."""
        output_path = tmp_path / "output.txt"

        with patch('pdfplumber.open') as mock_open:
            mock_page1 = MagicMock()
            mock_page1.extract_text.return_value = "Page 1 content"
            mock_page2 = MagicMock()
            mock_page2.extract_text.return_value = "Page 2 content"

            mock_pdf = MagicMock()
            mock_pdf.pages = [mock_page1, mock_page2]
            mock_open.return_value.__enter__ = MagicMock(return_value=mock_pdf)
            mock_open.return_value.__exit__ = MagicMock()

            result = await pdf_converter.convert(
                mock_pdf_file,
                output_path,
                output_format="text"
            )

            assert result == output_path
            assert output_path.exists()

    @pytest.mark.asyncio
    async def test_convert_creates_output_directory(
        self, pdf_converter: PdfConverter, mock_pdf_file: Path, tmp_path: Path
    ):
        """Test that conversion creates output directory if needed."""
        output_dir = tmp_path / "new_dir"
        output_path = output_dir / "output.txt"

        with patch('pdfplumber.open') as mock_open:
            mock_page = MagicMock()
            mock_page.extract_text.return_value = "Content"

            mock_pdf = MagicMock()
            mock_pdf.pages = [mock_page]
            mock_open.return_value.__enter__ = MagicMock(return_value=mock_pdf)
            mock_open.return_value.__exit__ = MagicMock()

            await pdf_converter.convert(
                mock_pdf_file,
                output_path,
                output_format="text"
            )

            assert output_dir.exists()

    @pytest.mark.asyncio
    async def test_convert_handles_pdf_error(
        self, pdf_converter: PdfConverter, mock_pdf_file: Path, tmp_path: Path
    ):
        """Test that conversion handles PDF errors."""
        output_path = tmp_path / "output.txt"

        with patch('pdfplumber.open') as mock_open:
            mock_open.side_effect = Exception("PDF read error")

            with pytest.raises(ConversionError):
                await pdf_converter.convert(
                    mock_pdf_file,
                    output_path,
                    output_format="text"
                )

    @pytest.mark.asyncio
    async def test_convert_multiple_pages(
        self, pdf_converter: PdfConverter, mock_pdf_file: Path, tmp_path: Path
    ):
        """Test conversion of multi-page PDF."""
        output_path = tmp_path / "output.txt"

        with patch('pdfplumber.open') as mock_open:
            pages = []
            for i in range(5):
                mock_page = MagicMock()
                mock_page.extract_text.return_value = f"Page {i + 1} content"
                pages.append(mock_page)

            mock_pdf = MagicMock()
            mock_pdf.pages = pages
            mock_open.return_value.__enter__ = MagicMock(return_value=mock_pdf)
            mock_open.return_value.__exit__ = MagicMock()

            await pdf_converter.convert(
                mock_pdf_file,
                output_path,
                output_format="text"
            )

            content = output_path.read_text()
            for i in range(5):
                assert f"Page {i + 1} content" in content

    @pytest.mark.asyncio
    async def test_convert_empty_pdf(
        self, pdf_converter: PdfConverter, mock_pdf_file: Path, tmp_path: Path
    ):
        """Test conversion of empty PDF."""
        output_path = tmp_path / "output.txt"

        with patch('pdfplumber.open') as mock_open:
            mock_pdf = MagicMock()
            mock_pdf.pages = []
            mock_open.return_value.__enter__ = MagicMock(return_value=mock_pdf)
            mock_open.return_value.__exit__ = MagicMock()

            result = await pdf_converter.convert(
                mock_pdf_file,
                output_path,
                output_format="text"
            )

            assert result == output_path
            assert output_path.exists()
