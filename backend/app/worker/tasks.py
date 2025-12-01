"""Celery tasks for invoice processing."""

import asyncio
import logging
import tempfile
from pathlib import Path
from uuid import UUID

from celery import Task
from celery.exceptions import Retry

from app.db.repository import InvoiceRepository
from app.services.extraction_service import ExtractionService
from app.services.llm_service import LLMService
from app.services.minio_service import MinIOService
from app.services.ocr_service import OCRService
from app.services.validation_service import ValidationService
from app.worker.celery_app import celery_app

logger = logging.getLogger(__name__)


class BaseTaskWithRetry(Task):
    """Base task class với retry logic."""

    autoretry_for = (Exception,)
    retry_kwargs = {"max_retries": 3, "countdown": 60}
    retry_backoff = True
    retry_backoff_max = 600
    retry_jitter = True

    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Handle task failure."""
        logger.error(f"Task {task_id} failed: {exc}", exc_info=einfo)
        super().on_failure(exc, task_id, args, kwargs, einfo)


def _run_async(coro):
    """Run async function in sync context."""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(coro)


@celery_app.task(
    bind=True,
    base=BaseTaskWithRetry,
    name="app.worker.tasks.process_ocr_task",
    queue="ocr_tasks",
    max_retries=3,
    default_retry_delay=60,
)
def process_ocr_task(self, invoice_id: str) -> dict:
    """
    Process invoice image với OCR.

    Args:
        invoice_id: Invoice UUID string

    Returns:
        Dictionary với OCR result
    """
    try:
        invoice_uuid = UUID(invoice_id)
        logger.info(f"Processing OCR task for invoice: {invoice_id}")

        # Get invoice từ database
        invoice = _run_async(InvoiceRepository.get_by_id(invoice_uuid))
        if not invoice:
            raise ValueError(f"Invoice not found: {invoice_id}")

        if not invoice.image_path:
            raise ValueError(f"Invoice has no image path: {invoice_id}")

        # Download image từ MinIO
        from app.services.minio_service import _get_minio_client
        from app.config import get_settings

        minio_settings = get_settings()
        minio_client = _get_minio_client()
        bucket_name = minio_settings.minio_bucket_name

        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp_file:
            tmp_path = Path(tmp_file.name)
            minio_client.fget_object(bucket_name, invoice.image_path, str(tmp_path))

        try:
            # Process với OCR service
            ocr_result = _run_async(OCRService.process_image(tmp_path))

            # Update invoice trong database
            from app.models.invoice import InvoiceUpdate

            updates = InvoiceUpdate(
                ocr_text=ocr_result.text,
                extracted_data={
                    "ocr_result": {
                        "text": ocr_result.text,
                        "confidence": float(ocr_result.confidence),
                        "lines": [
                            {
                                "text": line.text,
                                "confidence": float(line.confidence),
                            }
                            for line in ocr_result.lines
                        ],
                    }
                },
                status="PROCESSING",  # Ready for LLM extraction
            )

            _run_async(InvoiceRepository.update(invoice_uuid, updates))

            logger.info(f"OCR task completed for invoice: {invoice_id}")

            return {
                "invoice_id": invoice_id,
                "status": "success",
                "ocr_text_length": len(ocr_result.text),
                "confidence": float(ocr_result.confidence),
            }

        finally:
            # Clean up temporary file
            if tmp_path.exists():
                tmp_path.unlink()

    except Exception as exc:
        logger.error(f"OCR task failed for invoice {invoice_id}: {exc}", exc_info=True)

        # Update invoice status to FAILED
        try:
            invoice_uuid = UUID(invoice_id)
            from app.models.invoice import InvoiceUpdate

            updates = InvoiceUpdate(status="FAILED")
            _run_async(InvoiceRepository.update(invoice_uuid, updates))
        except Exception as update_error:
            logger.error(f"Failed to update invoice status: {update_error}")

        # Retry task
        raise self.retry(exc=exc)


@celery_app.task(
    bind=True,
    base=BaseTaskWithRetry,
    name="app.worker.tasks.process_llm_extraction_task",
    queue="ai_extraction",
    max_retries=3,
    default_retry_delay=120,
)
def process_llm_extraction_task(self, invoice_id: str) -> dict:
    """
    Extract structured data từ OCR text với LLM.

    Args:
        invoice_id: Invoice UUID string

    Returns:
        Dictionary với extraction result
    """
    try:
        invoice_uuid = UUID(invoice_id)
        logger.info(f"Processing LLM extraction task for invoice: {invoice_id}")

        # Get invoice từ database
        invoice = _run_async(InvoiceRepository.get_by_id(invoice_uuid))
        if not invoice:
            raise ValueError(f"Invoice not found: {invoice_id}")

        if not invoice.ocr_text:
            raise ValueError(f"Invoice has no OCR text: {invoice_id}")

        # Extract data với LLM
        llm_service = LLMService()
        raw_extracted_data = _run_async(
            llm_service.extract_invoice_data_with_retry(invoice.ocr_text, max_retries=3)
        )

        # Normalize extracted data
        normalized_data = ExtractionService.normalize_data(raw_extracted_data)

        # Validate extracted data
        validation_result = ValidationService.validate_invoice(normalized_data)

        # Update invoice trong database
        from app.models.invoice import InvoiceUpdate

        updates = InvoiceUpdate(
            invoice_serial=normalized_data.get("invoice_serial"),
            invoice_number=normalized_data.get("invoice_number"),
            date=normalized_data.get("date"),
            seller_name=normalized_data.get("seller_name"),
            seller_tax_id=normalized_data.get("seller_tax_id"),
            seller_address=normalized_data.get("seller_address"),
            buyer_name=normalized_data.get("buyer_name"),
            buyer_tax_id=normalized_data.get("buyer_tax_id"),
            buyer_address=normalized_data.get("buyer_address"),
            total_amount_pre_tax=normalized_data.get("total_amount_pre_tax"),
            tax_rate=normalized_data.get("tax_rate"),
            tax_amount=normalized_data.get("tax_amount"),
            total_amount=normalized_data.get("total_amount"),
            confidence_score=validation_result.confidence_score,
            extracted_data={
                "raw": raw_extracted_data,
                "normalized": normalized_data,
                "validation": {
                    "is_valid": validation_result.is_valid,
                    "errors": validation_result.errors,
                    "warnings": validation_result.warnings,
                },
            },
            status="COMPLETED" if validation_result.is_valid else "REVIEW_NEEDED",
        )

        _run_async(InvoiceRepository.update(invoice_uuid, updates))

        logger.info(f"LLM extraction task completed for invoice: {invoice_id}")

        return {
            "invoice_id": invoice_id,
            "status": "success",
            "is_valid": validation_result.is_valid,
            "confidence_score": float(validation_result.confidence_score),
        }

    except Exception as exc:
        logger.error(f"LLM extraction task failed for invoice {invoice_id}: {exc}", exc_info=True)

        # Update invoice status
        try:
            invoice_uuid = UUID(invoice_id)
            from app.models.invoice import InvoiceUpdate

            updates = InvoiceUpdate(status="FAILED")
            _run_async(InvoiceRepository.update(invoice_uuid, updates))
        except Exception as update_error:
            logger.error(f"Failed to update invoice status: {update_error}")

        # Retry task
        raise self.retry(exc=exc)


@celery_app.task(
    bind=True,
    name="app.worker.tasks.process_invoice_pipeline",
    queue="ocr_tasks",
)
def process_invoice_pipeline(self, invoice_id: str) -> dict:
    """
    Complete invoice processing pipeline: OCR -> LLM Extraction.

    Args:
        invoice_id: Invoice UUID string

    Returns:
        Dictionary với pipeline result
    """
    try:
        logger.info(f"Starting invoice processing pipeline for: {invoice_id}")

        # Step 1: Process OCR
        ocr_result = process_ocr_task.delay(invoice_id)
        ocr_result.get(timeout=600)  # Wait for OCR completion

        # Step 2: Process LLM extraction
        extraction_result = process_llm_extraction_task.delay(invoice_id)
        extraction_result.get(timeout=600)  # Wait for extraction completion

        logger.info(f"Invoice processing pipeline completed for: {invoice_id}")

        return {
            "invoice_id": invoice_id,
            "status": "success",
            "ocr_task_id": ocr_result.id,
            "extraction_task_id": extraction_result.id,
        }

    except Exception as exc:
        logger.error(f"Invoice pipeline failed for {invoice_id}: {exc}", exc_info=True)
        raise
