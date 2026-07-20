"""Schemas package for the Conversor Universal application."""

from .conversion import (
    ConversionCreateSchema,
    ConversionResponseSchema,
    ConversionListResponseSchema,
    ConversionDetailResponseSchema,
)
from .result import (
    ResultResponseSchema,
    ResultDetailResponseSchema,
    ResultListResponseSchema,
    ResultDownloadResponseSchema,
)

__all__ = [
    "ConversionCreateSchema",
    "ConversionResponseSchema",
    "ConversionListResponseSchema",
    "ConversionDetailResponseSchema",
    "ResultResponseSchema",
    "ResultDetailResponseSchema",
    "ResultListResponseSchema",
    "ResultDownloadResponseSchema",
]
