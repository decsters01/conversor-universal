"""Dependency injection for the Conversor Universal API."""

from typing import Optional

from fastapi import Depends, HTTPException, status

from ..services.conversion_service import ConversionService
from ..services.file_service import FileService
from ..services.packaging_service import PackagingService
from ..services.progress_service import ProgressService


# Singleton instances
_conversion_service: Optional[ConversionService] = None
_file_service: Optional[FileService] = None
_progress_service: Optional[ProgressService] = None
_packaging_service: Optional[PackagingService] = None


def get_progress_service() -> ProgressService:
    """Get or create ProgressService instance."""
    global _progress_service
    if _progress_service is None:
        _progress_service = ProgressService()
    return _progress_service


def get_conversion_service() -> ConversionService:
    """Get or create ConversionService instance (shares ProgressService singleton)."""
    global _conversion_service
    if _conversion_service is None:
        _conversion_service = ConversionService(
            progress_service=get_progress_service()
        )
    elif _conversion_service._progress_service is None:
        _conversion_service.set_progress_service(get_progress_service())
    return _conversion_service


def get_file_service() -> FileService:
    """Get or create FileService instance."""
    global _file_service
    if _file_service is None:
        _file_service = FileService()
    return _file_service


def get_packaging_service() -> PackagingService:
    """Get or create PackagingService instance."""
    global _packaging_service
    if _packaging_service is None:
        _packaging_service = PackagingService()
    return _packaging_service


# Dependency injection functions for FastAPI
async def get_conversion_service_dep() -> ConversionService:
    """FastAPI dependency for ConversionService."""
    return get_conversion_service()


async def get_file_service_dep() -> FileService:
    """FastAPI dependency for FileService."""
    return get_file_service()


async def get_progress_service_dep() -> ProgressService:
    """FastAPI dependency for ProgressService."""
    return get_progress_service()


async def get_packaging_service_dep() -> PackagingService:
    """FastAPI dependency for PackagingService."""
    return get_packaging_service()


# Validation dependencies
async def validate_conversion_id(conversion_id: str) -> str:
    """Validate conversion ID format."""
    import re
    uuid_pattern = re.compile(
        r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',
        re.IGNORECASE
    )
    if not uuid_pattern.match(conversion_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid conversion ID format"
        )
    return conversion_id


async def validate_pagination(
    limit: int = 20,
    offset: int = 0,
) -> dict:
    """Validate pagination parameters."""
    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Limit must be between 1 and 100"
        )
    if offset < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Offset must be non-negative"
        )
    return {"limit": limit, "offset": offset}
