"""Task management endpoints."""

import logging
from typing import Any

from fastapi import APIRouter, HTTPException, status

from app.worker.tasks import process_invoice_pipeline, process_llm_extraction_task, process_ocr_task
from app.worker.utils import cancel_task, get_queue_status, get_task_status, get_worker_status

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/tasks/{task_id}", status_code=status.HTTP_200_OK)
async def get_task(task_id: str) -> dict[str, Any]:
    """Get task status by ID."""
    task_status = get_task_status(task_id)

    if task_status.get("status") == "UNKNOWN":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task not found: {task_id}",
        )

    return task_status


@router.post("/tasks/{task_id}/cancel", status_code=status.HTTP_200_OK)
async def cancel_task_endpoint(task_id: str) -> dict[str, Any]:
    """Cancel a task."""
    success = cancel_task(task_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to cancel task: {task_id}",
        )

    return {"task_id": task_id, "status": "cancelled", "success": True}


@router.get("/tasks/queue/status", status_code=status.HTTP_200_OK)
async def get_queue_status_endpoint() -> dict[str, Any]:
    """Get queue status."""
    return get_queue_status()


@router.get("/tasks/workers/status", status_code=status.HTTP_200_OK)
async def get_worker_status_endpoint() -> dict[str, Any]:
    """Get worker status."""
    return get_worker_status()


@router.post("/tasks/invoices/{invoice_id}/process-ocr", status_code=status.HTTP_202_ACCEPTED)
async def queue_ocr_task(invoice_id: str) -> dict[str, Any]:
    """Queue OCR processing task for invoice."""
    try:
        task = process_ocr_task.delay(invoice_id)
        return {
            "task_id": task.id,
            "invoice_id": invoice_id,
            "status": "queued",
            "message": "OCR task queued successfully",
        }
    except Exception as e:
        logger.error(f"Failed to queue OCR task: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to queue OCR task: {str(e)}",
        )


@router.post("/tasks/invoices/{invoice_id}/process-extraction", status_code=status.HTTP_202_ACCEPTED)
async def queue_extraction_task(invoice_id: str) -> dict[str, Any]:
    """Queue LLM extraction task for invoice."""
    try:
        task = process_llm_extraction_task.delay(invoice_id)
        return {
            "task_id": task.id,
            "invoice_id": invoice_id,
            "status": "queued",
            "message": "LLM extraction task queued successfully",
        }
    except Exception as e:
        logger.error(f"Failed to queue extraction task: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to queue extraction task: {str(e)}",
        )


@router.post("/tasks/invoices/{invoice_id}/process-pipeline", status_code=status.HTTP_202_ACCEPTED)
async def queue_pipeline_task(invoice_id: str) -> dict[str, Any]:
    """Queue complete processing pipeline for invoice."""
    try:
        task = process_invoice_pipeline.delay(invoice_id)
        return {
            "task_id": task.id,
            "invoice_id": invoice_id,
            "status": "queued",
            "message": "Invoice processing pipeline queued successfully",
        }
    except Exception as e:
        logger.error(f"Failed to queue pipeline task: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to queue pipeline task: {str(e)}",
        )

