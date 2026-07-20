"""PDF converter for the Conversor Universal application."""

import asyncio
from pathlib import Path
from typing import Optional

import pdfplumber

from .base import BaseConverter, ConversionError, MetadataError, ValidationError
from ..models.enums import FileType


class PdfConverter(BaseConverter):
    """Converter for PDF files."""

    def __init__(self):
        """Initialize PDF converter."""
        super().__init__()
        self._supported_input_types = [FileType.PDF]
        self._supported_extensions = [".pdf"]

    async def validate(self, file_path: Path) -> bool:
        """
        Validate if the file is a valid PDF.

        Args:
            file_path: Path to the PDF file

        Returns:
            True if file is valid

        Raises:
            ValidationError: If file is not a valid PDF
        """
        if not file_path.exists():
            raise ValidationError(f"File not found: {file_path}", file_path)

        if not self.can_convert(file_path):
            raise ValidationError(
                f"Unsupported format: {file_path.suffix}",
                file_path
            )

        try:
            # Try to open the PDF
            with pdfplumber.open(str(file_path)) as pdf:
                # Check if PDF has pages
                if len(pdf.pages) == 0:
                    raise ValidationError("PDF has no pages", file_path)
            return True

        except ValidationError:
            raise
        except Exception as e:
            raise ValidationError(f"Invalid PDF file: {e}", file_path)

    async def get_metadata(self, file_path: Path) -> dict:
        """
        Extract metadata from PDF file.

        Args:
            file_path: Path to the PDF file

        Returns:
            Dictionary containing PDF metadata

        Raises:
            MetadataError: If metadata extraction fails
        """
        try:
            with pdfplumber.open(str(file_path)) as pdf:
                metadata = {
                    "page_count": len(pdf.pages),
                }

                # Get first page dimensions if available
                if pdf.pages:
                    first_page = pdf.pages[0]
                    metadata["page_width"] = first_page.width
                    metadata["page_height"] = first_page.height

                # Try to get PDF metadata
                if hasattr(pdf, 'metadata') and pdf.metadata:
                    for key, value in pdf.metadata.items():
                        if isinstance(value, (str, int, float)):
                            metadata[key.lower()] = value

                return metadata

        except Exception as e:
            raise MetadataError(f"Failed to extract metadata: {e}", file_path)

    async def convert(
        self,
        input_path: Path,
        output_path: Path,
        output_format: str = "text",
        **kwargs
    ) -> Path:
        """
        Convert PDF to text.

        Args:
            input_path: Path to the input PDF
            output_path: Path where the text should be saved
            output_format: Desired output format (text)
            **kwargs: Additional parameters

        Returns:
            Path to the text file

        Raises:
            ConversionError: If conversion fails
        """
        try:
            # Ensure output directory exists
            self._ensure_directory(output_path)

            # Extract text from PDF
            text = await self._extract_text(input_path)

            # Write text to output file
            output_path.write_text(text, encoding="utf-8")

            return output_path

        except ConversionError:
            raise
        except Exception as e:
            raise ConversionError(f"PDF conversion failed: {e}", input_path)

    async def _extract_text(self, input_path: Path) -> str:
        """
        Extract text from PDF file.

        Args:
            input_path: Path to the PDF file

        Returns:
            Extracted text
        """
        try:
            # Run extraction in a thread pool
            text = await asyncio.to_thread(
                self._extract_text_sync,
                input_path
            )
            return text

        except Exception as e:
            raise ConversionError(f"Text extraction failed: {e}", input_path)

    def _extract_text_sync(self, input_path: Path) -> str:
        """
        Synchronous text extraction from PDF.

        Args:
            input_path: Path to the PDF file

        Returns:
            Extracted text
        """
        texts = []

        with pdfplumber.open(str(input_path)) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                try:
                    # Extract text from page
                    page_text = page.extract_text()

                    if page_text:
                        # Add page header
                        texts.append(f"--- Página {page_num} ---")
                        texts.append(page_text)
                        texts.append("")  # Empty line between pages

                except Exception as e:
                    # Log error but continue with other pages
                    texts.append(f"--- Página {page_num} ---")
                    texts.append(f"[Erro ao extrair texto: {e}]")
                    texts.append("")

        return "\n".join(texts)

    async def extract_page_text(
        self,
        input_path: Path,
        page_number: int,
    ) -> str:
        """
        Extract text from a specific page.

        Args:
            input_path: Path to the PDF file
            page_number: Page number (1-based)

        Returns:
            Extracted text from the page

        Raises:
            ConversionError: If extraction fails
        """
        try:
            with pdfplumber.open(str(input_path)) as pdf:
                # Validate page number
                if page_number < 1 or page_number > len(pdf.pages):
                    raise ConversionError(
                        f"Invalid page number: {page_number}. "
                        f"PDF has {len(pdf.pages)} pages."
                    )

                # Extract text from specified page
                page = pdf.pages[page_number - 1]
                text = page.extract_text() or ""

                return text

        except ConversionError:
            raise
        except Exception as e:
            raise ConversionError(f"Page extraction failed: {e}", input_path)

    async def extract_tables(
        self,
        input_path: Path,
        page_number: Optional[int] = None,
    ) -> list:
        """
        Extract tables from PDF.

        Args:
            input_path: Path to the PDF file
            page_number: Specific page number (optional)

        Returns:
            List of extracted tables
        """
        try:
            tables = []

            with pdfplumber.open(str(input_path)) as pdf:
                if page_number:
                    # Extract from specific page
                    if page_number < 1 or page_number > len(pdf.pages):
                        raise ConversionError(f"Invalid page number: {page_number}")

                    page = pdf.pages[page_number - 1]
                    page_tables = page.extract_tables()
                    tables.extend(page_tables)
                else:
                    # Extract from all pages
                    for page in pdf.pages:
                        page_tables = page.extract_tables()
                        tables.extend(page_tables)

            return tables

        except ConversionError:
            raise
        except Exception as e:
            raise ConversionError(f"Table extraction failed: {e}", input_path)
