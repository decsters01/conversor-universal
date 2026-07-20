"""Conversion service for the Conversor Universal application."""

import asyncio
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from uuid import UUID, uuid4

from ..models.conversion import Conversion, ConversionCreate
from ..models.enums import ConversionStatus, FileType, OutputFormat
from ..models.result import Result, ResultListResponse, ResultResponse
from ..pipeline.engine import PipelineEngine
from .file_service import FileService
from .progress_service import ProgressService


def _max_concurrent_conversions() -> int:
    """Read MAX_CONCURRENT_CONVERSIONS from env (default 2 for desktop CPU)."""
    raw = os.getenv("MAX_CONCURRENT_CONVERSIONS", "2").strip()
    try:
        value = int(raw)
    except ValueError:
        return 2
    return max(1, value)


class ConversionStorage:
    """In-memory storage for conversions."""

    def __init__(self):
        """Initialize storage."""
        self._conversions: Dict[UUID, Conversion] = {}
        self._results: Dict[UUID, List[Result]] = {}

    def save(self, conversion: Conversion) -> Conversion:
        """Save a conversion."""
        self._conversions[conversion.id] = conversion
        return conversion

    def get(self, conversion_id: UUID) -> Optional[Conversion]:
        """Get a conversion by ID."""
        return self._conversions.get(conversion_id)

    def list(
        self,
        limit: int = 20,
        offset: int = 0,
        status: Optional[str] = None,
    ) -> Dict:
        """List conversions with pagination."""
        conversions = list(self._conversions.values())

        # Filter by status if provided
        if status:
            conversions = [c for c in conversions if c.status.value == status]

        # Sort by creation date (newest first)
        conversions.sort(key=lambda c: c.created_at, reverse=True)

        # Apply pagination
        total = len(conversions)
        paginated = conversions[offset:offset + limit]

        return {
            "total": total,
            "limit": limit,
            "offset": offset,
            "conversions": paginated,
        }

    def save_results(self, conversion_id: UUID, results: List[Result]) -> None:
        """Save results for a conversion."""
        self._results[conversion_id] = results

    def get_results(
        self,
        conversion_id: UUID,
        limit: int = 20,
        offset: int = 0,
    ) -> Dict:
        """Get results for a conversion."""
        results = self._results.get(conversion_id, [])
        total = len(results)
        paginated = results[offset:offset + limit]

        return {
            "total": total,
            "limit": limit,
            "offset": offset,
            "results": paginated,
        }

    def get_all_results(self, conversion_id: UUID) -> List[Result]:
        """Get all results for a conversion (no pagination)."""
        return list(self._results.get(conversion_id, []))

    def get_result(self, result_id: UUID) -> Optional[Result]:
        """Get a specific result by ID."""
        for results in self._results.values():
            for result in results:
                if result.id == result_id:
                    return result
        return None


class ConversionService:
    """Service for conversion operations."""

    def __init__(self, progress_service: Optional[ProgressService] = None):
        """Initialize conversion service."""
        self._storage = ConversionStorage()
        self._file_service = FileService()
        self._pipeline_engine = PipelineEngine()
        self._progress_service = progress_service
        self._tasks: Dict[UUID, asyncio.Task] = {}
        self._concurrency = asyncio.Semaphore(_max_concurrent_conversions())

    def set_progress_service(self, progress_service: ProgressService) -> None:
        """Attach ProgressService for WebSocket updates (DI wiring)."""
        self._progress_service = progress_service

    async def create_conversion(
        self,
        conversion_create: ConversionCreate,
    ) -> Conversion:
        """
        Create a new conversion job.

        Args:
            conversion_create: Conversion creation data

        Returns:
            Created Conversion object

        Raises:
            ValueError: If validation fails
        """
        # Validate input
        if conversion_create.input_type == "folder":
            if not conversion_create.folder_path:
                raise ValueError("folder_path is required for folder input type")

            validation = self._validate_folder(conversion_create.folder_path)
            if not validation["valid"]:
                raise ValueError(validation.get("error", "Invalid folder"))

            total_files = validation["total_files"]

        elif conversion_create.input_type == "files":
            if not conversion_create.selected_files:
                raise ValueError("selected_files is required for files input type")

            validation = self._validate_files(conversion_create.selected_files)
            if not validation["valid"]:
                detail = "; ".join(validation.get("errors") or [])
                raise ValueError(detail or validation.get("error", "Invalid files"))

            total_files = validation["total_files"]

        else:
            raise ValueError(f"Invalid input_type: {conversion_create.input_type}")

        # Create conversion object
        conversion = Conversion(
            id=uuid4(),
            input_type=conversion_create.input_type,
            folder_path=conversion_create.folder_path,
            selected_files=conversion_create.selected_files,
            output_directory=conversion_create.output_directory,
            output_format=conversion_create.output_format,
            status=ConversionStatus.PENDING,
            total_files=total_files,
        )

        # Save to storage
        self._storage.save(conversion)

        # Start conversion in background (queued by concurrency semaphore)
        task = asyncio.create_task(self._run_conversion_job(conversion.id))
        self._tasks[conversion.id] = task
        task.add_done_callback(lambda t, cid=conversion.id: self._on_task_done(cid, t))

        return conversion

    async def _run_conversion_job(self, conversion_id: UUID) -> None:
        """Acquire concurrency slot then execute conversion."""
        async with self._concurrency:
            await self._execute_conversion(conversion_id)

    def _on_task_done(self, conversion_id: UUID, task: asyncio.Task) -> None:
        """Clean up finished task; suppress unhandled CancelledError noise."""
        self._tasks.pop(conversion_id, None)
        if task.cancelled():
            return
        try:
            exc = task.exception()
            if exc is not None:
                # Logged by _execute_conversion; keep callback silent
                pass
        except asyncio.CancelledError:
            pass

    def _validate_folder(self, folder_path: str) -> Dict:
        """Validate a folder for conversion."""
        return self._file_service.validate_folder(folder_path)

    def _validate_files(self, file_paths: List[str]) -> Dict:
        """Validate selected files."""
        valid_files = []
        errors = []

        for file_path in file_paths:
            if self._file_service.validate_file(file_path):
                valid_files.append(file_path)
            else:
                errors.append(f"Invalid file: {file_path}")

        return {
            "valid": len(valid_files) > 0,
            "total_files": len(valid_files),
            "errors": errors,
        }

    async def _emit_progress(
        self,
        conversion: Conversion,
        message: Optional[str] = None,
        file_name: Optional[str] = None,
    ) -> None:
        """Send progress over WebSocket when ProgressService is wired."""
        if self._progress_service is None:
            return
        await self._progress_service.send_progress(
            conversion.id,
            progress=conversion.progress,
            status=conversion.status.value,
            message=message,
            file_name=file_name,
        )

    async def _await_control(self, conversion_id: UUID) -> ConversionStatus:
        """
        Block while PAUSED; return the latest status.

        Pause is cooperative between files (and after CancelledError on cancel).
        """
        while True:
            conversion = self._storage.get(conversion_id)
            if conversion is None:
                return ConversionStatus.FAILED

            if conversion.status == ConversionStatus.PAUSED:
                await asyncio.sleep(0.25)
                continue

            return conversion.status

    async def _execute_conversion(self, conversion_id: UUID) -> None:
        """
        Execute the conversion process.

        Args:
            conversion_id: ID of conversion to execute
        """
        conversion = self._storage.get(conversion_id)
        if conversion is None:
            return

        results: List[Result] = []

        try:
            # Update status to running
            conversion.status = ConversionStatus.RUNNING
            conversion.started_at = datetime.utcnow()
            conversion.updated_at = datetime.utcnow()
            conversion.estimated_time_remaining = None
            self._storage.save(conversion)
            await self._emit_progress(conversion, message="Conversão iniciada")

            # Get list of files to convert
            if conversion.input_type == "folder":
                file_paths = self._file_service.scan_folder(conversion.folder_path)
            else:
                file_paths = [Path(fp) for fp in conversion.selected_files]

            # Convert each file
            for i, file_path in enumerate(file_paths):
                control = await self._await_control(conversion_id)
                if control == ConversionStatus.CANCELLED:
                    break

                # Refresh conversion from storage (pause/cancel may have mutated it)
                conversion = self._storage.get(conversion_id)
                if conversion is None or conversion.status == ConversionStatus.CANCELLED:
                    break

                try:
                    # Create pipeline for this file
                    file_type = self._file_service.get_file_type(file_path.suffix)
                    pipeline = self._pipeline_engine.create_pipeline(
                        input_type=file_type,
                        output_format=conversion.output_format,
                    )

                    # Execute pipeline (cancellable via task.cancel on cancel_conversion)
                    output_dir = Path(conversion.output_directory)
                    result = await self._pipeline_engine.execute_pipeline(
                        pipeline,
                        file_path,
                        output_dir,
                    )

                    # Refresh after long-running work (cancel may have been requested)
                    conversion = self._storage.get(conversion_id)
                    if conversion is None:
                        break

                    # Determine output filename based on format
                    if conversion.output_format in [
                        OutputFormat.AUDIO_ONLY,
                        OutputFormat.VIDEO_TO_AUDIO,
                    ]:
                        output_filename = f"{file_path.stem}.mp3"
                    elif conversion.output_format in [
                        OutputFormat.FULL_TEXT,
                        OutputFormat.VIDEO_TO_TEXT,
                        OutputFormat.AUDIO_TO_TEXT,
                        OutputFormat.OCR_ONLY,
                        OutputFormat.PDF_TEXT,
                        OutputFormat.IMAGE_TO_TEXT,
                    ]:
                        output_filename = f"{file_path.stem}.txt"
                    else:
                        output_filename = f"{file_path.stem}.txt"

                    # Create result object (keep finished file even if cancel follows)
                    conversion_result = Result(
                        id=uuid4(),
                        conversion_id=conversion.id,
                        file_id=uuid4(),
                        original_filename=file_path.name,
                        output_filename=output_filename,
                        output_path=result.output_file,
                        file_type=file_type,
                        output_format=conversion.output_format.value,
                        processing_time=result.processing_time,
                        error=result.error,
                    )

                    results.append(conversion_result)

                    # Update progress — preserve CANCELLED if set during this file
                    was_cancelled = conversion.status == ConversionStatus.CANCELLED
                    conversion.processed_files = i + 1
                    if result.status == "completed":
                        conversion.successful_files += 1
                    else:
                        conversion.failed_files += 1
                        if result.error:
                            conversion.errors.append(result.error)

                    conversion.progress = (i + 1) / len(file_paths)
                    conversion.estimated_time_remaining = self._estimate_remaining_seconds(
                        conversion
                    )
                    conversion.updated_at = datetime.utcnow()
                    if was_cancelled:
                        conversion.status = ConversionStatus.CANCELLED
                    self._storage.save(conversion)
                    # Persist partial results so ZIP works even after cancel
                    self._storage.save_results(conversion.id, list(results))
                    await self._emit_progress(
                        conversion,
                        message=f"Processado {i + 1}/{len(file_paths)}",
                        file_name=file_path.name,
                    )

                    if was_cancelled:
                        break

                except asyncio.CancelledError:
                    raise
                except Exception as e:
                    conversion = self._storage.get(conversion_id)
                    if conversion is None:
                        break
                    conversion.failed_files += 1
                    conversion.errors.append(str(e))
                    conversion.processed_files = i + 1
                    conversion.progress = (i + 1) / len(file_paths)
                    conversion.estimated_time_remaining = self._estimate_remaining_seconds(
                        conversion
                    )
                    conversion.updated_at = datetime.utcnow()
                    self._storage.save(conversion)
                    self._storage.save_results(conversion.id, list(results))
                    if self._progress_service:
                        await self._progress_service.send_error(
                            conversion.id,
                            error=str(e),
                            file_name=file_path.name,
                        )

            # Final status (unless already cancelled)
            conversion = self._storage.get(conversion_id)
            if conversion is None:
                return

            self._storage.save_results(conversion.id, list(results))

            if conversion.status == ConversionStatus.CANCELLED:
                conversion.completed_at = datetime.utcnow()
                conversion.estimated_time_remaining = 0
                conversion.updated_at = datetime.utcnow()
                self._storage.save(conversion)
                await self._emit_progress(conversion, message="Conversão cancelada")
                return

            if conversion.failed_files == 0:
                conversion.status = ConversionStatus.COMPLETED
            elif conversion.successful_files == 0:
                conversion.status = ConversionStatus.FAILED
            else:
                conversion.status = ConversionStatus.COMPLETED

            conversion.completed_at = datetime.utcnow()
            conversion.estimated_time_remaining = 0
            conversion.updated_at = datetime.utcnow()
            self._storage.save(conversion)

            if self._progress_service:
                if conversion.status == ConversionStatus.COMPLETED:
                    await self._progress_service.send_complete(conversion.id)
                else:
                    await self._emit_progress(conversion, message="Conversão finalizada com erros")

        except asyncio.CancelledError:
            conversion = self._storage.get(conversion_id)
            if conversion is not None:
                conversion.status = ConversionStatus.CANCELLED
                conversion.completed_at = datetime.utcnow()
                conversion.estimated_time_remaining = 0
                conversion.updated_at = datetime.utcnow()
                self._storage.save(conversion)
                self._storage.save_results(conversion.id, list(results))
                await self._emit_progress(conversion, message="Conversão cancelada")
            raise
        except Exception as e:
            conversion = self._storage.get(conversion_id)
            if conversion is not None:
                conversion.status = ConversionStatus.FAILED
                conversion.errors.append(str(e))
                conversion.updated_at = datetime.utcnow()
                self._storage.save(conversion)
                self._storage.save_results(conversion.id, list(results))
                if self._progress_service:
                    await self._progress_service.send_error(conversion.id, error=str(e))

    def _estimate_remaining_seconds(self, conversion: Conversion) -> Optional[int]:
        """Estimate remaining seconds from average time per processed file."""
        if not conversion.started_at or conversion.processed_files <= 0:
            return None

        remaining = conversion.total_files - conversion.processed_files
        if remaining <= 0:
            return 0

        elapsed = (datetime.utcnow() - conversion.started_at).total_seconds()
        if elapsed <= 0:
            return None

        avg_per_file = elapsed / conversion.processed_files
        return max(0, int(round(avg_per_file * remaining)))

    async def get_conversion(
        self,
        conversion_id: UUID,
    ) -> Optional[Conversion]:
        """
        Get a conversion by ID.

        Args:
            conversion_id: Conversion ID

        Returns:
            Conversion object or None
        """
        return self._storage.get(conversion_id)

    async def list_conversions(
        self,
        limit: int = 20,
        offset: int = 0,
        status: Optional[str] = None,
    ) -> Dict:
        """
        List conversions with pagination.

        Args:
            limit: Number of items per page
            offset: Offset for pagination
            status: Filter by status

        Returns:
            Dictionary with conversions and pagination info
        """
        return self._storage.list(limit, offset, status)

    async def cancel_conversion(self, conversion_id: UUID) -> None:
        """
        Cancel a conversion and stop in-flight work when possible.

        Args:
            conversion_id: Conversion ID

        Raises:
            ValueError: If conversion not found
        """
        conversion = self._storage.get(conversion_id)
        if not conversion:
            raise ValueError("Conversion not found")

        if conversion.status in (
            ConversionStatus.COMPLETED,
            ConversionStatus.FAILED,
            ConversionStatus.CANCELLED,
        ):
            raise ValueError(
                f"Cannot cancel conversion in state: {conversion.status.value}"
            )

        conversion.status = ConversionStatus.CANCELLED
        conversion.updated_at = datetime.utcnow()
        self._storage.save(conversion)

        task = self._tasks.get(conversion_id)
        if task is not None and not task.done():
            task.cancel()

        if self._progress_service:
            await self._progress_service.send_status(
                conversion_id,
                status=ConversionStatus.CANCELLED.value,
                message="Conversão cancelada",
            )

    async def pause_conversion(self, conversion_id: UUID) -> None:
        """
        Pause a conversion (cooperative: takes effect between files).

        Args:
            conversion_id: Conversion ID

        Raises:
            ValueError: If conversion not found
        """
        conversion = self._storage.get(conversion_id)
        if not conversion:
            raise ValueError("Conversion not found")

        if conversion.status == ConversionStatus.RUNNING:
            conversion.status = ConversionStatus.PAUSED
            conversion.updated_at = datetime.utcnow()
            self._storage.save(conversion)
            if self._progress_service:
                await self._progress_service.send_status(
                    conversion_id,
                    status=ConversionStatus.PAUSED.value,
                    message="Conversão pausada",
                )

    async def resume_conversion(self, conversion_id: UUID) -> None:
        """
        Resume a paused conversion.

        Args:
            conversion_id: Conversion ID

        Raises:
            ValueError: If conversion not found
        """
        conversion = self._storage.get(conversion_id)
        if not conversion:
            raise ValueError("Conversion not found")

        if conversion.status == ConversionStatus.PAUSED:
            conversion.status = ConversionStatus.RUNNING
            conversion.updated_at = datetime.utcnow()
            self._storage.save(conversion)
            if self._progress_service:
                await self._progress_service.send_status(
                    conversion_id,
                    status=ConversionStatus.RUNNING.value,
                    message="Conversão retomada",
                )

    async def get_all_results(self, conversion_id: UUID) -> List[Result]:
        """
        Get all Result objects for packaging/download.

        Args:
            conversion_id: Conversion ID

        Returns:
            List of Result objects

        Raises:
            ValueError: If conversion not found
        """
        conversion = self._storage.get(conversion_id)
        if not conversion:
            raise ValueError("Conversion not found")
        return self._storage.get_all_results(conversion_id)

    async def get_results(
        self,
        conversion_id: UUID,
        limit: int = 20,
        offset: int = 0,
    ) -> ResultListResponse:
        """
        Get results for a conversion.

        Args:
            conversion_id: Conversion ID
            limit: Number of items per page
            offset: Offset for pagination

        Returns:
            ResultListResponse with results

        Raises:
            ValueError: If conversion not found
        """
        conversion = self._storage.get(conversion_id)
        if not conversion:
            raise ValueError("Conversion not found")

        result_data = self._storage.get_results(conversion_id, limit, offset)

        # Convert Result objects to ResultResponse
        results_response = []
        for result in result_data["results"]:
            results_response.append(ResultResponse(
                id=result.id,
                conversion_id=result.conversion_id,
                file_id=result.file_id,
                original_filename=result.original_filename,
                output_filename=result.output_filename,
                file_type=result.file_type,
                output_format=result.output_format,
                error=result.error,
                processing_time=result.processing_time,
                created_at=result.created_at,
            ))

        return ResultListResponse(
            total=result_data["total"],
            limit=result_data["limit"],
            offset=result_data["offset"],
            results=results_response,
        )

    async def get_result(self, result_id: UUID) -> Optional[Result]:
        """
        Get a specific result by ID.

        Args:
            result_id: Result ID

        Returns:
            Result object or None
        """
        return self._storage.get_result(result_id)
