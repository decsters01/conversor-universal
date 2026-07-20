"""Packaging service for the Conversor Universal application."""

import shutil
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from uuid import UUID

from ..models.result import Result


class PackagingService:
    """Service for packaging conversion results."""

    def __init__(self):
        """Initialize packaging service."""
        self._temp_dir = Path(tempfile.gettempdir()) / "conversor_universal"
        self._temp_dir.mkdir(parents=True, exist_ok=True)

    async def create_zip(
        self,
        conversion_id: UUID,
        results: Optional[List[Result]] = None,
    ) -> Path:
        """
        Create a ZIP file with all results for a conversion.

        Args:
            conversion_id: Conversion ID
            results: List of Result objects with output_path set

        Returns:
            Path to the created ZIP file

        Raises:
            ValueError: If no results found or no files could be packed
        """
        if not results:
            raise ValueError("No results found for conversion")

        # Create ZIP filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"conversion_{conversion_id}_{timestamp}.zip"
        zip_path = self._temp_dir / zip_filename

        try:
            files_added = 0
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
                for result in results:
                    if result.error:
                        continue
                    if not result.output_path:
                        continue
                    output = Path(result.output_path)
                    if not output.exists():
                        continue
                    arcname = result.output_filename or output.name
                    zipf.write(output, arcname)
                    files_added += 1

            if files_added == 0:
                if zip_path.exists():
                    zip_path.unlink()
                raise ValueError("No output files available to pack into ZIP")

            return zip_path

        except ValueError:
            raise
        except Exception as e:
            # Clean up on error
            if zip_path.exists():
                zip_path.unlink()
            raise ValueError(f"Failed to create ZIP: {e}") from e

    async def create_zip_from_directory(
        self,
        directory: Path,
        conversion_id: UUID,
    ) -> Path:
        """
        Create a ZIP file from a directory.

        Args:
            directory: Directory to zip
            conversion_id: Conversion ID

        Returns:
            Path to the created ZIP file

        Raises:
            ValueError: If directory doesn't exist
        """
        if not directory.exists():
            raise ValueError(f"Directory not found: {directory}")

        # Create ZIP filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"conversion_{conversion_id}_{timestamp}.zip"
        zip_path = self._temp_dir / zip_filename

        try:
            # Create ZIP file
            shutil.make_archive(
                str(zip_path.with_suffix('')),
                'zip',
                directory
            )

            return zip_path

        except Exception as e:
            # Clean up on error
            if zip_path.exists():
                zip_path.unlink()
            raise ValueError(f"Failed to create ZIP: {e}")

    async def cleanup_old_files(self, max_age_hours: int = 24) -> int:
        """
        Clean up old temporary ZIP files.

        Args:
            max_age_hours: Maximum age in hours

        Returns:
            Number of files cleaned up
        """
        import time

        cleaned = 0
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600

        for file_path in self._temp_dir.glob("*.zip"):
            try:
                # Check file age
                file_age = current_time - file_path.stat().st_mtime
                if file_age > max_age_seconds:
                    file_path.unlink()
                    cleaned += 1
            except Exception:
                continue

        return cleaned

    def get_zip_path(self, zip_filename: str) -> Path:
        """
        Get full path for a ZIP file.

        Args:
            zip_filename: ZIP filename

        Returns:
            Full path to the ZIP file
        """
        return self._temp_dir / zip_filename

    async def extract_zip(
        self,
        zip_path: Path,
        extract_to: Path,
    ) -> List[Path]:
        """
        Extract a ZIP file.

        Args:
            zip_path: Path to the ZIP file
            extract_to: Directory to extract to

        Returns:
            List of extracted file paths
        """
        if not zip_path.exists():
            raise ValueError(f"ZIP file not found: {zip_path}")

        extract_to.mkdir(parents=True, exist_ok=True)
        extracted_files = []

        try:
            with zipfile.ZipFile(zip_path, 'r') as zipf:
                # Validate entries to prevent Zip Slip
                for name in zipf.namelist():
                    target = (extract_to / name).resolve()
                    if not str(target).startswith(str(extract_to.resolve())):
                        raise ValueError(f"Zip entry attempts path traversal: {name}")

                # Extract all files
                zipf.extractall(extract_to)

                # Get list of extracted files
                for name in zipf.namelist():
                    extracted_path = extract_to / name
                    if extracted_path.exists():
                        extracted_files.append(extracted_path)

            return extracted_files

        except Exception as e:
            raise ValueError(f"Failed to extract ZIP: {e}")

    def get_zip_size(self, zip_path: Path) -> int:
        """
        Get size of a ZIP file.

        Args:
            zip_path: Path to the ZIP file

        Returns:
            Size in bytes
        """
        if not zip_path.exists():
            return 0

        return zip_path.stat().st_size

    def list_zip_contents(self, zip_path: Path) -> List[str]:
        """
        List contents of a ZIP file.

        Args:
            zip_path: Path to the ZIP file

        Returns:
            List of filenames in the ZIP
        """
        if not zip_path.exists():
            return []

        try:
            with zipfile.ZipFile(zip_path, 'r') as zipf:
                return zipf.namelist()
        except Exception:
            return []
