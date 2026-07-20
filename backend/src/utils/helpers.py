"""Helper utilities for the Conversor Universal application."""

import hashlib
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Optional
from uuid import uuid4


def open_native_folder_dialog(title: str = "Selecionar Pasta") -> Optional[str]:
    """
    Open the OS native folder picker dialog (tkinter).

    Returns the selected absolute path, or None if the user cancels.

    Note: tkinter is optional — Python embeddable (instalador Electron) não inclui
    tkinter. No desktop, o renderer deve usar IPC Electron (desktopAPI.selectFolder).
    """
    try:
        import tkinter as tk
        from tkinter import filedialog
    except ImportError as e:
        raise RuntimeError(
            "Seletor de pastas via tkinter indisponível neste runtime. "
            "Use o app Electron (diálogo nativo) ou informe o caminho manualmente."
        ) from e

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        selected = filedialog.askdirectory(title=title, mustexist=True)
    finally:
        root.destroy()

    if not selected:
        return None

    return str(Path(selected).resolve())


def open_native_files_dialog(
    title: str = "Selecionar Arquivos",
) -> list[str]:
    """
    Open the OS native multi-file picker dialog (tkinter).

    Returns a list of absolute paths, or an empty list if the user cancels.

    Note: tkinter is optional — Python embeddable (instalador Electron) não inclui
    tkinter. No desktop, o renderer deve usar IPC Electron (desktopAPI.selectFiles).
    """
    try:
        import tkinter as tk
        from tkinter import filedialog
    except ImportError as e:
        raise RuntimeError(
            "Seletor de arquivos via tkinter indisponível neste runtime. "
            "Use o app Electron (diálogo nativo) ou selecione uma pasta."
        ) from e

    filetypes = [
        (
            "Arquivos suportados",
            "*.mp4 *.avi *.mkv *.mov *.wmv *.flv *.webm *.m4v "
            "*.mp3 *.wav *.flac *.aac *.ogg *.wma *.m4a *.opus "
            "*.jpg *.jpeg *.png *.gif *.bmp *.webp *.tiff *.tif *.pdf",
        ),
        ("Todos os arquivos", "*.*"),
    ]

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        selected = filedialog.askopenfilenames(title=title, filetypes=filetypes)
    finally:
        root.destroy()

    if not selected:
        return []

    return [str(Path(path).resolve()) for path in selected]


def generate_unique_filename(original_name: str, extension: str) -> str:
    """
    Generate a unique filename with timestamp and UUID.

    Args:
        original_name: Original filename without extension
        extension: File extension (with dot)

    Returns:
        Unique filename
    """
    # Remove special characters from original name
    clean_name = re.sub(r'[^\w\s-]', '', original_name)
    clean_name = re.sub(r'[-\s]+', '_', clean_name).strip('_')

    # Add timestamp and short UUID
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    short_uuid = str(uuid4())[:8]

    return f"{clean_name}_{timestamp}_{short_uuid}{extension}"


def get_file_hash(file_path: str) -> str:
    """
    Calculate MD5 hash of a file.

    Args:
        file_path: Path to the file

    Returns:
        MD5 hash string
    """
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.

    Args:
        size_bytes: Size in bytes

    Returns:
        Formatted size string (e.g., "1.5 MB")
    """
    if size_bytes == 0:
        return "0 B"

    units = ["B", "KB", "MB", "GB", "TB"]
    unit_index = 0
    size = float(size_bytes)

    while size >= 1024 and unit_index < len(units) - 1:
        size /= 1024
        unit_index += 1

    if unit_index == 0:
        return f"{int(size)} {units[unit_index]}"
    else:
        return f"{size:.1f} {units[unit_index]}"


def format_duration(seconds: Optional[float]) -> str:
    """
    Format duration in human-readable format.

    Args:
        seconds: Duration in seconds

    Returns:
        Formatted duration string (e.g., "1h 30m 15s")
    """
    if seconds is None or seconds < 0:
        return "Unknown"

    seconds = int(seconds)
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60

    parts = []
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    if secs > 0 or not parts:
        parts.append(f"{secs}s")

    return " ".join(parts)


def get_mime_type(extension: str) -> str:
    """
    Get MIME type from file extension.

    Args:
        extension: File extension (with or without dot)

    Returns:
        MIME type string
    """
    ext = extension.lower()
    if not ext.startswith("."):
        ext = f".{ext}"

    mime_types = {
        # Video
        ".mp4": "video/mp4",
        ".avi": "video/x-msvideo",
        ".mkv": "video/x-matroska",
        ".mov": "video/quicktime",
        ".wmv": "video/x-ms-wmv",
        ".flv": "video/x-flv",
        ".webm": "video/webm",
        # Audio
        ".mp3": "audio/mpeg",
        ".wav": "audio/wav",
        ".flac": "audio/flac",
        ".aac": "audio/aac",
        ".ogg": "audio/ogg",
        ".wma": "audio/x-ms-wma",
        ".m4a": "audio/mp4",
        # Image
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".bmp": "image/bmp",
        ".webp": "image/webp",
        ".tiff": "image/tiff",
        ".tif": "image/tiff",
        # Document
        ".pdf": "application/pdf",
    }

    return mime_types.get(ext, "application/octet-stream")


def ensure_directory(path: str) -> Path:
    """
    Ensure directory exists, creating it if necessary.

    Args:
        path: Directory path

    Returns:
        Path object
    """
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def get_temp_directory() -> Path:
    """Get temporary directory for processing."""
    import tempfile
    temp_dir = Path(tempfile.gettempdir()) / "conversor_universal_temp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    return temp_dir


def cleanup_temp_file(file_path: Path) -> None:
    """
    Safely remove a temporary file.

    Args:
        file_path: Path to the file to remove
    """
    try:
        if file_path.exists():
            file_path.unlink()
    except OSError:
        pass


def truncate_text(text: str, max_length: int = 100) -> str:
    """
    Truncate text to specified length with ellipsis.

    Args:
        text: Text to truncate
        max_length: Maximum length

    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."
