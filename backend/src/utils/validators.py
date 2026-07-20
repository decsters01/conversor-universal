"""Validation utilities for the Conversor Universal application."""

import os
from pathlib import Path
from typing import List, Optional, Set

from ..models.enums import FileType

# Supported file extensions by category
VIDEO_EXTENSIONS: Set[str] = {".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v"}
AUDIO_EXTENSIONS: Set[str] = {".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a", ".opus"}
IMAGE_EXTENSIONS: Set[str] = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff", ".tif"}
PDF_EXTENSIONS: Set[str] = {".pdf"}

# All supported extensions
ALL_SUPPORTED_EXTENSIONS: Set[str] = (
    VIDEO_EXTENSIONS | AUDIO_EXTENSIONS | IMAGE_EXTENSIONS | PDF_EXTENSIONS
)

# Maximum file size (1 GB)
MAX_FILE_SIZE: int = 1 * 1024 * 1024 * 1024


def get_file_type(extension: str) -> FileType:
    """
    Determine file type from extension.

    Args:
        extension: File extension (with or without leading dot)

    Returns:
        FileType enum value
    """
    ext = extension.lower()
    if not ext.startswith("."):
        ext = f".{ext}"

    if ext in VIDEO_EXTENSIONS:
        return FileType.VIDEO
    elif ext in AUDIO_EXTENSIONS:
        return FileType.AUDIO
    elif ext in IMAGE_EXTENSIONS:
        return FileType.IMAGE
    elif ext in PDF_EXTENSIONS:
        return FileType.PDF
    else:
        return FileType.UNKNOWN


def get_supported_extensions() -> Set[str]:
    """Return set of all supported file extensions."""
    return ALL_SUPPORTED_EXTENSIONS


def validate_file_extension(extension: str) -> bool:
    """
    Check if file extension is supported.

    Args:
        extension: File extension to validate

    Returns:
        True if extension is supported
    """
    ext = extension.lower()
    if not ext.startswith("."):
        ext = f".{ext}"
    return ext in ALL_SUPPORTED_EXTENSIONS


def validate_file_path(file_path: str) -> bool:
    """
    Validate if file path exists and is accessible.

    Args:
        file_path: Path to the file

    Returns:
        True if file exists and is accessible
    """
    path = Path(file_path)
    return path.exists() and path.is_file()


def validate_directory_path(dir_path: str) -> bool:
    """
    Validate if directory path exists and is accessible.

    Args:
        dir_path: Path to the directory

    Returns:
        True if directory exists and is accessible
    """
    path = Path(dir_path)
    return path.exists() and path.is_dir()


def validate_file_size(file_path: str, max_size: int = MAX_FILE_SIZE) -> bool:
    """
    Validate if file size is within limits.

    Args:
        file_path: Path to the file
        max_size: Maximum allowed size in bytes

    Returns:
        True if file size is within limits
    """
    try:
        size = os.path.getsize(file_path)
        return size <= max_size
    except OSError:
        return False


def validate_output_directory(output_path: str) -> bool:
    """
    Validate output directory exists or can be created.

    Args:
        output_path: Path to the output directory

    Returns:
        True if directory exists or was created successfully
    """
    path = Path(output_path)
    try:
        path.mkdir(parents=True, exist_ok=True)
        return True
    except OSError:
        return False


def sanitize_file_path(file_path: str) -> str:
    """
    Sanitize file path to prevent path traversal attacks.

    Args:
        file_path: Raw file path string

    Returns:
        Sanitized file path
    """
    # Remove null bytes
    sanitized = file_path.replace("\0", "")

    # Resolve to absolute path and normalize
    path = Path(sanitized).resolve()

    # Convert back to string
    return str(path)


def scan_folder(folder_path: str, recursive: bool = True) -> List[Path]:
    """
    Scan a folder for supported files.

    Args:
        folder_path: Path to the folder to scan
        recursive: Whether to scan subfolders recursively

    Returns:
        List of Path objects for supported files
    """
    path = Path(folder_path)
    if not path.exists() or not path.is_dir():
        return []

    supported_files: List[Path] = []

    if recursive:
        pattern = "**/*"
    else:
        pattern = "*"

    for file_path in path.glob(pattern):
        if file_path.is_file() and validate_file_extension(file_path.suffix):
            supported_files.append(file_path)

    return sorted(supported_files)


def validate_folder_for_conversion(folder_path: str) -> dict:
    """
    Validate a folder for conversion and return statistics.

    Args:
        folder_path: Path to the folder

    Returns:
        Dictionary with validation results and file statistics
    """
    resolved = str(Path(folder_path).resolve()) if folder_path else ""

    if not validate_directory_path(folder_path):
        return {
            "valid": False,
            "path": resolved or folder_path,
            "recursive": True,
            "error": "Directory does not exist or is not accessible",
            "total_files": 0,
            "supported_files": 0,
            "files_by_type": {},
            "files": [],
            "errors": []
        }

    # Always recursive: include all supported files in subfolders
    files = scan_folder(folder_path, recursive=True)
    root = Path(resolved)
    files_by_type: dict[str, int] = {}
    file_entries: List[dict] = []
    errors: List[str] = []

    for file_path in files:
        file_type = get_file_type(file_path.suffix)
        type_name = file_type.value
        files_by_type[type_name] = files_by_type.get(type_name, 0) + 1

        try:
            relative = str(file_path.resolve().relative_to(root))
        except ValueError:
            relative = file_path.name

        try:
            size = file_path.stat().st_size
        except OSError:
            size = 0

        file_entries.append({
            "name": file_path.name,
            "path": str(file_path.resolve()),
            "relative_path": relative.replace("\\", "/"),
            "type": type_name,
            "size": size,
            "extension": file_path.suffix.lower(),
        })

    if not files:
        errors.append("Nenhum arquivo suportado encontrado na pasta nem nas subpastas")

    return {
        "valid": len(files) > 0,
        "path": resolved,
        "recursive": True,
        "error": errors[0] if errors else None,
        "total_files": len(files),
        "supported_files": len(files),
        "files_by_type": files_by_type,
        "files": file_entries,
        "errors": errors
    }
