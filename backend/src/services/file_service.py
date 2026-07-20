"""File service for the Conversor Universal application."""

import os
from pathlib import Path
from typing import Dict, List, Optional
from uuid import uuid4

from ..models.enums import FileType, FileStatus
from ..models.file import File, FileMetadata
from ..utils.validators import (
    get_file_type,
    get_supported_extensions,
    scan_folder,
    validate_directory_path,
    validate_file_extension,
    validate_file_path,
    validate_file_size,
    validate_folder_for_conversion,
)


class FileService:
    """Service for file operations."""

    def scan_folder(
        self,
        folder_path: str,
        recursive: bool = True,
    ) -> List[Path]:
        """
        Scan a folder for supported files.

        Args:
            folder_path: Path to the folder
            recursive: Whether to scan recursively

        Returns:
            List of Path objects for supported files
        """
        return scan_folder(folder_path, recursive)

    def get_file_type(self, extension: str) -> FileType:
        """
        Determine file type from extension.

        Args:
            extension: File extension

        Returns:
            FileType enum value
        """
        return get_file_type(extension)

    def validate_file(self, file_path: str) -> bool:
        """
        Validate if a file exists and is accessible.

        Args:
            file_path: Path to the file

        Returns:
            True if file is valid
        """
        return validate_file_path(file_path)

    def get_file_size(self, file_path: str) -> int:
        """
        Get file size in bytes.

        Args:
            file_path: Path to the file

        Returns:
            File size in bytes
        """
        try:
            return os.path.getsize(file_path)
        except OSError:
            return 0

    def create_file_info(self, file_path: str) -> File:
        """
        Create File info object from path.

        Args:
            file_path: Path to the file

        Returns:
            File object with file information
        """
        path = Path(file_path)
        extension = path.suffix.lower()
        file_type = self.get_file_type(extension)
        size = self.get_file_size(file_path)

        return File(
            id=uuid4(),
            name=path.name,
            path=str(path),
            file_type=file_type,
            extension=extension,
            size=size,
            status=FileStatus.PENDING,
            metadata=FileMetadata(),
        )

    def validate_folder(self, folder_path: str) -> Dict:
        """
        Validate a folder for conversion.

        Args:
            folder_path: Path to the folder

        Returns:
            Dictionary with validation results
        """
        return validate_folder_for_conversion(folder_path)

    def get_supported_extensions(self) -> set:
        """
        Get all supported file extensions.

        Returns:
            Set of supported extensions
        """
        return get_supported_extensions()

    def batch_create_file_info(self, file_paths: List[str]) -> List[File]:
        """
        Create File info objects for multiple files.

        Args:
            file_paths: List of file paths

        Returns:
            List of File objects
        """
        files = []
        for file_path in file_paths:
            try:
                file_info = self.create_file_info(file_path)
                files.append(file_info)
            except Exception:
                # Skip invalid files
                continue
        return files

    def get_files_by_type(
        self,
        files: List[File],
        file_type: FileType,
    ) -> List[File]:
        """
        Filter files by type.

        Args:
            files: List of File objects
            file_type: Type to filter by

        Returns:
            Filtered list of File objects
        """
        return [f for f in files if f.file_type == file_type]

    def get_total_size(self, files: List[File]) -> int:
        """
        Calculate total size of files.

        Args:
            files: List of File objects

        Returns:
            Total size in bytes
        """
        return sum(f.size for f in files)

    def group_files_by_type(self, files: List[File]) -> Dict[FileType, List[File]]:
        """
        Group files by type.

        Args:
            files: List of File objects

        Returns:
            Dictionary mapping FileType to list of File objects
        """
        groups: Dict[FileType, List[File]] = {}
        for file in files:
            if file.file_type not in groups:
                groups[file.file_type] = []
            groups[file.file_type].append(file)
        return groups
