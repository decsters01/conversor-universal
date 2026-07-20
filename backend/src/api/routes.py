"""API routes for the Conversor Universal application."""

import asyncio
import logging
from pathlib import Path
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

from ..models.conversion import (
    ConversionCreate,
    ConversionDetailResponse,
    ConversionListResponse,
    ConversionResponse,
)
from ..models.result import ResultListResponse
from .dependencies import (
    get_conversion_service,
    get_packaging_service,
    get_progress_service,
)
from ..utils.helpers import open_native_files_dialog, open_native_folder_dialog
from ..utils.validators import sanitize_file_path, validate_folder_for_conversion

logger = logging.getLogger(__name__)

router = APIRouter()


# ===========================================
# Format Endpoints
# ===========================================

@router.get("/formats", response_model=dict)
async def get_supported_formats():
    """Get list of supported file formats."""
    from ..utils.validators import VIDEO_EXTENSIONS, AUDIO_EXTENSIONS, IMAGE_EXTENSIONS, PDF_EXTENSIONS

    return {
        "video": sorted(list(VIDEO_EXTENSIONS)),
        "audio": sorted(list(AUDIO_EXTENSIONS)),
        "image": sorted(list(IMAGE_EXTENSIONS)),
        "pdf": sorted(list(PDF_EXTENSIONS)),
    }


# ===========================================
# Folder Validation Endpoints
# ===========================================

@router.post("/folders/browse", response_model=dict)
async def browse_folder(
    title: str = Query(default="Selecionar Pasta", min_length=1, max_length=120),
):
    """
    Open the native OS folder picker and return the selected path.

    Used by the local UI for input or output folder selection.
    """
    dialog_title = title.strip() or "Selecionar Pasta"

    try:
        selected = await asyncio.to_thread(
            open_native_folder_dialog,
            dialog_title,
        )
    except Exception as e:
        logger.error(f"Failed to open folder dialog: {e}")
        raise HTTPException(
            status_code=500,
            detail="Não foi possível abrir o seletor de pastas",
        ) from e

    if not selected:
        return {"cancelled": True, "path": None}

    return {"cancelled": False, "path": selected}


@router.post("/files/browse", response_model=dict)
async def browse_files(
    title: str = Query(default="Selecionar Arquivos", min_length=1, max_length=120),
):
    """
    Open the native OS multi-file picker and return absolute paths.

    Used by the local UI for individual file selection (input_type=files).
    Absolute paths are required — the browser File API only exposes basenames.
    """
    dialog_title = title.strip() or "Selecionar Arquivos"

    try:
        selected = await asyncio.to_thread(
            open_native_files_dialog,
            dialog_title,
        )
    except Exception as e:
        logger.error(f"Failed to open files dialog: {e}")
        raise HTTPException(
            status_code=500,
            detail="Não foi possível abrir o seletor de arquivos",
        ) from e

    if not selected:
        return {"cancelled": True, "paths": []}

    return {"cancelled": False, "paths": selected}


@router.post("/folders/validate", response_model=dict)
async def validate_folder(folder_path: str):
    """
    Validate a folder for conversion (recursive scan of all subfolders).

    Returns folder statistics and validation results.
    """
    sanitized_path = sanitize_file_path(folder_path)
    result = validate_folder_for_conversion(sanitized_path)
    if not result["valid"]:
        raise HTTPException(
            status_code=400,
            detail=result.get("error") or "Pasta inválida ou sem arquivos suportados",
        )
    return result


# ===========================================
# Conversion Endpoints
# ===========================================

@router.post("/conversions", response_model=ConversionResponse, status_code=201)
async def create_conversion(conversion: ConversionCreate):
    """
    Create a new conversion job.

    - **input_type**: 'folder' or 'files'
    - **folder_path**: Path to input folder (required if input_type is 'folder')
    - **selected_files**: List of file paths (required if input_type is 'files')
    - **output_format**: Desired output format
    - **output_directory**: Directory to save results
    """
    conversion_service = get_conversion_service()
    try:
        result = await conversion_service.create_conversion(conversion)
        return result
    except ValueError as e:
        logger.warning(f"Conversion validation error: {e}")
        raise HTTPException(
            status_code=400,
            detail=str(e) or "Invalid conversion parameters",
        )
    except Exception as e:
        logger.error(f"Error creating conversion: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/conversions", response_model=ConversionListResponse)
async def list_conversions(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    status: Optional[str] = None,
):
    """List all conversion jobs with optional filtering."""
    conversion_service = get_conversion_service()
    result = await conversion_service.list_conversions(limit, offset, status)
    return result


@router.get("/conversions/{conversion_id}", response_model=ConversionDetailResponse)
async def get_conversion(conversion_id: UUID):
    """Get detailed information about a specific conversion."""
    conversion_service = get_conversion_service()
    result = await conversion_service.get_conversion(conversion_id)
    if not result:
        raise HTTPException(status_code=404, detail="Conversion not found")
    return result


@router.post("/conversions/{conversion_id}/cancel", response_model=dict)
async def cancel_conversion(conversion_id: UUID):
    """Cancel a running conversion."""
    conversion_service = get_conversion_service()
    try:
        await conversion_service.cancel_conversion(conversion_id)
        return {"message": "Conversion cancelled successfully"}
    except ValueError as e:
        detail = str(e)
        if "not found" in detail.lower():
            raise HTTPException(status_code=404, detail=detail)
        raise HTTPException(status_code=400, detail=detail)


@router.post("/conversions/{conversion_id}/pause", response_model=dict)
async def pause_conversion(conversion_id: UUID):
    """Pause a running conversion."""
    conversion_service = get_conversion_service()
    try:
        await conversion_service.pause_conversion(conversion_id)
        return {"message": "Conversion paused successfully"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/conversions/{conversion_id}/resume", response_model=dict)
async def resume_conversion(conversion_id: UUID):
    """Resume a paused conversion."""
    conversion_service = get_conversion_service()
    try:
        await conversion_service.resume_conversion(conversion_id)
        return {"message": "Conversion resumed successfully"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ===========================================
# Results Endpoints
# ===========================================

@router.get("/conversions/{conversion_id}/results", response_model=ResultListResponse)
async def get_conversion_results(
    conversion_id: UUID,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    """Get results for a specific conversion."""
    conversion_service = get_conversion_service()
    try:
        result = await conversion_service.get_results(conversion_id, limit, offset)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/results/{result_id}/download")
async def download_result(result_id: UUID):
    """Download a specific conversion result."""
    conversion_service = get_conversion_service()
    try:
        result = await conversion_service.get_result(result_id)
        if not result:
            raise HTTPException(status_code=404, detail="Result not found")

        # Validate file path is within allowed directory
        file_path = Path(result.output_path).resolve()
        conversion = await conversion_service.get_conversion(result.conversion_id)
        if conversion and conversion.output_directory:
            allowed_dir = Path(conversion.output_directory).resolve()
            if not str(file_path).startswith(str(allowed_dir)):
                logger.warning(
                    f"Path traversal attempt blocked: {file_path} not in {allowed_dir}"
                )
                raise HTTPException(status_code=403, detail="Access denied")

        return FileResponse(
            path=str(file_path),
            filename=result.output_filename,
            media_type="application/octet-stream",
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading result: {e}")
        raise HTTPException(status_code=500, detail="Error downloading result")


@router.get("/conversions/{conversion_id}/download")
async def download_all_results(conversion_id: UUID):
    """Download all results for a conversion as a ZIP file."""
    conversion_service = get_conversion_service()
    packaging_service = get_packaging_service()
    try:
        conversion = await conversion_service.get_conversion(conversion_id)
        if not conversion:
            raise HTTPException(status_code=404, detail="Conversion not found")

        results = await conversion_service.get_all_results(conversion_id)
        if not results:
            raise HTTPException(
                status_code=404,
                detail="No results available for this conversion",
            )

        zip_path = await packaging_service.create_zip(conversion_id, results)
        return FileResponse(
            path=str(zip_path),
            filename=f"conversion_{conversion_id}.zip",
            media_type="application/zip",
        )
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating ZIP: {e}")
        raise HTTPException(status_code=500, detail="Error creating ZIP")


# ===========================================
# WebSocket Endpoint for Progress
# (mounted at /ws/... in main.py — not under /api/v1)
# ===========================================

async def websocket_conversion_progress(websocket: WebSocket, conversion_id: UUID):
    """
    WebSocket endpoint for real-time conversion progress.

    Path: ws://host/ws/conversions/{conversion_id}
    """
    progress_service = get_progress_service()
    conversion_service = get_conversion_service()

    await websocket.accept()
    try:
        await progress_service.register_client(conversion_id, websocket)

        while True:
            data = await websocket.receive_text()
            if data == "cancel":
                try:
                    await conversion_service.cancel_conversion(conversion_id)
                except ValueError as e:
                    await websocket.send_json({
                        "type": "error",
                        "conversion_id": str(conversion_id),
                        "error": str(e),
                    })
            elif data == "pause":
                try:
                    await conversion_service.pause_conversion(conversion_id)
                except ValueError as e:
                    await websocket.send_json({
                        "type": "error",
                        "conversion_id": str(conversion_id),
                        "error": str(e),
                    })
            elif data == "resume":
                try:
                    await conversion_service.resume_conversion(conversion_id)
                except ValueError as e:
                    await websocket.send_json({
                        "type": "error",
                        "conversion_id": str(conversion_id),
                        "error": str(e),
                    })

    except WebSocketDisconnect:
        await progress_service.unregister_client(conversion_id, websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await progress_service.unregister_client(conversion_id, websocket)
