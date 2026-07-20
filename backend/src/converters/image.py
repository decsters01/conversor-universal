"""Image converter for the Conversor Universal application."""

import asyncio
from pathlib import Path
from typing import Optional

from PIL import Image

from .base import BaseConverter, ConversionError, MetadataError, ValidationError
from ..models.enums import FileType


class ImageConverter(BaseConverter):
    """Converter for image files using OCR."""

    def __init__(self, ocr_engine: str = "easyocr"):
        """
        Initialize image converter.

        Args:
            ocr_engine: OCR engine to use ('easyocr' or 'tesseract')
        """
        super().__init__()
        self._supported_input_types = [FileType.IMAGE]
        self._supported_extensions = [
            ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff", ".tif"
        ]
        self._ocr_engine = ocr_engine

    async def validate(self, file_path: Path) -> bool:
        """
        Validate if the file is a valid image.

        Args:
            file_path: Path to the image file

        Returns:
            True if file is valid

        Raises:
            ValidationError: If file is not a valid image
        """
        if not file_path.exists():
            raise ValidationError(f"File not found: {file_path}", file_path)

        if not self.can_convert(file_path):
            raise ValidationError(
                f"Unsupported image format: {file_path.suffix}",
                file_path
            )

        try:
            # Try to open the image
            with Image.open(file_path) as img:
                img.verify()
            return True

        except Exception as e:
            raise ValidationError(f"Invalid image file: {e}", file_path)

    async def get_metadata(self, file_path: Path) -> dict:
        """
        Extract metadata from image file.

        Args:
            file_path: Path to the image file

        Returns:
            Dictionary containing image metadata

        Raises:
            MetadataError: If metadata extraction fails
        """
        try:
            with Image.open(file_path) as img:
                return {
                    "width": img.width,
                    "height": img.height,
                    "format": img.format,
                    "mode": img.mode,
                }

        except Exception as e:
            raise MetadataError(f"Failed to extract metadata: {e}", file_path)

    async def convert(
        self,
        input_path: Path,
        output_path: Path,
        ocr_engine: Optional[str] = None,
        **kwargs
    ) -> Path:
        """
        Convert image to text using OCR.

        Args:
            input_path: Path to the input image
            output_path: Path where the text should be saved
            ocr_engine: OCR engine to use ('easyocr' or 'tesseract')
            **kwargs: Additional parameters

        Returns:
            Path to the text file

        Raises:
            ConversionError: If conversion fails
        """
        engine = ocr_engine or self._ocr_engine

        try:
            # Ensure output directory exists
            self._ensure_directory(output_path)

            # Perform OCR
            if engine == "easyocr":
                text = await self._ocr_easyocr(input_path)
            elif engine == "tesseract":
                text = await self._ocr_tesseract(input_path)
            else:
                raise ConversionError(f"Unsupported OCR engine: {engine}")

            # Write text to output file
            output_path.write_text(text, encoding="utf-8")

            return output_path

        except ConversionError:
            raise
        except Exception as e:
            raise ConversionError(f"Image conversion failed: {e}", input_path)

    async def _ocr_easyocr(self, input_path: Path) -> str:
        """
        Perform OCR using EasyOCR.

        Args:
            input_path: Path to the image file

        Returns:
            Extracted text
        """
        try:
            import easyocr

            # Run OCR in a thread pool
            text = await asyncio.to_thread(
                self._run_easyocr,
                input_path
            )
            return text

        except ImportError:
            raise ConversionError("EasyOCR is not installed")
        except Exception as e:
            raise ConversionError(f"EasyOCR failed: {e}", input_path)

    def _run_easyocr(self, input_path: Path) -> str:
        """
        Run EasyOCR synchronously.

        Args:
            input_path: Path to the image file

        Returns:
            Extracted text
        """
        import easyocr

        # Initialize reader with Portuguese and English
        reader = easyocr.Reader(['pt', 'en'], gpu=False)

        # Read text from image
        results = reader.readtext(str(input_path))

        # Combine all text regions
        texts = []
        for (bbox, text, prob) in results:
            if prob > 0.5:  # Only include high-confidence results
                texts.append(text)

        return "\n".join(texts)

    async def _ocr_tesseract(self, input_path: Path) -> str:
        """
        Perform OCR using Tesseract.

        Args:
            input_path: Path to the image file

        Returns:
            Extracted text
        """
        try:
            import pytesseract

            # Run OCR in a thread pool
            text = await asyncio.to_thread(
                self._run_tesseract,
                input_path
            )
            return text

        except ImportError:
            raise ConversionError("Tesseract is not installed")
        except Exception as e:
            raise ConversionError(f"Tesseract failed: {e}", input_path)

    def _run_tesseract(self, input_path: Path) -> str:
        """
        Run Tesseract OCR synchronously.

        Args:
            input_path: Path to the image file

        Returns:
            Extracted text
        """
        import pytesseract

        # Open image
        image = Image.open(input_path)

        # Configure Tesseract for Portuguese
        custom_config = r'--oem 3 --psm 6 -l por+eng'

        # Perform OCR
        text = pytesseract.image_to_string(image, config=custom_config)

        return text.strip()

    async def ocr_region(
        self,
        input_path: Path,
        x: int,
        y: int,
        width: int,
        height: int,
        ocr_engine: Optional[str] = None,
    ) -> str:
        """
        Perform OCR on a specific region of the image.

        Args:
            input_path: Path to the image file
            x: X coordinate of the region
            y: Y coordinate of the region
            width: Width of the region
            height: Height of the region
            ocr_engine: OCR engine to use

        Returns:
            Extracted text from the region
        """
        engine = ocr_engine or self._ocr_engine

        try:
            with Image.open(input_path) as img:
                # Crop the region
                region = img.crop((x, y, x + width, y + height))

                # Save to temporary file
                temp_path = input_path.parent / f"{input_path.stem}_region.png"
                region.save(temp_path)

                try:
                    # Perform OCR on the region
                    if engine == "easyocr":
                        text = await self._ocr_easyocr(temp_path)
                    else:
                        text = await self._ocr_tesseract(temp_path)

                    return text
                finally:
                    # Clean up temporary file
                    if temp_path.exists():
                        temp_path.unlink()

        except Exception as e:
            raise ConversionError(f"Region OCR failed: {e}", input_path)
