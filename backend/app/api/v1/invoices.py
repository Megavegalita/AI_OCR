"""Invoice management endpoints."""

import logging
from uuid import UUID

from fastapi import APIRouter, File, HTTPException, UploadFile, status
from pydantic import BaseModel

from app.config import get_settings
from app.db.repository import InvoiceRepository
from app.models.invoice import Invoice, InvoiceCreate
from app.services.minio_service import MinIOService

logger = logging.getLogger(__name__)
router = APIRouter()
settings = get_settings()


class InvoiceResponse(BaseModel):
    """Invoice response model."""

    id: str
    status: str
    message: str


class InvoiceListResponse(BaseModel):
    """Invoice list response model."""

    items: list[Invoice]
    total: int
    limit: int
    offset: int


@router.post("/invoices/upload", status_code=status.HTTP_201_CREATED, response_model=InvoiceResponse)
async def upload_invoice(file: UploadFile = File(...)) -> InvoiceResponse:
    """Upload invoice image for processing."""
    # Validate file type
    if not file.content_type or file.content_type not in settings.allowed_file_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed types: {', '.join(settings.allowed_file_types)}",
        )

    # Validate file size
    file_bytes = await file.read()
    if len(file_bytes) > settings.max_upload_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size: {settings.max_upload_size / 1024 / 1024}MB",
        )

    try:
        # Upload to MinIO
        from uuid import uuid4
        object_name = f"invoices/{uuid4().hex}/{file.filename}"
        await MinIOService.upload_file_bytes(file_bytes, object_name, file.content_type)

        # Get file URL
        image_url = await MinIOService.get_file_url(object_name)

        # Create invoice record
        invoice_data = InvoiceCreate(
            status="PENDING",
            image_url=image_url,
            image_path=object_name,
        )

        invoice = await InvoiceRepository.create(invoice_data)

        # Queue OCR task
        from app.worker.tasks import process_ocr_task

        try:
            ocr_task = process_ocr_task.delay(str(invoice.id))
            logger.info(f"OCR task queued for invoice {invoice.id}: {ocr_task.id}")
        except Exception as e:
            logger.error(f"Failed to queue OCR task: {e}")
            # Continue even if task queueing fails

        return InvoiceResponse(
            id=str(invoice.id),
            status=invoice.status,
            message="Invoice uploaded successfully. Processing will start shortly.",
        )

    except Exception as e:
        logger.error(f"Failed to upload invoice: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload invoice",
        )


@router.get("/invoices/{invoice_id}", response_model=Invoice)
async def get_invoice(invoice_id: str) -> Invoice:
    """Get invoice details by ID."""
    try:
        invoice_uuid = UUID(invoice_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid invoice ID format")

    invoice = await InvoiceRepository.get_by_id(invoice_uuid)

    if not invoice:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invoice not found")

    return invoice


@router.get("/invoices", response_model=InvoiceListResponse)
async def list_invoices(
    status: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> InvoiceListResponse:
    """List invoices with optional filters."""
    if status:
        valid_statuses = ["PENDING", "PROCESSING", "COMPLETED", "REVIEW_NEEDED", "APPROVED", "REJECTED", "FAILED"]
        if status not in valid_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status. Valid statuses: {', '.join(valid_statuses)}",
            )

    invoices = await InvoiceRepository.list(status=status, limit=limit, offset=offset)

    return InvoiceListResponse(
        items=invoices,
        total=len(invoices),  # TODO: Get actual total count
        limit=limit,
        offset=offset,
    )


@router.put("/invoices/{invoice_id}", response_model=Invoice)
async def update_invoice(invoice_id: str, updates: dict) -> Invoice:
    """Update invoice data."""
    from app.models.invoice import InvoiceUpdate

    try:
        invoice_uuid = UUID(invoice_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid invoice ID format")

    invoice_update = InvoiceUpdate(**updates)
    invoice = await InvoiceRepository.update(invoice_uuid, invoice_update)

    if not invoice:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invoice not found")

    return invoice


@router.post("/invoices/{invoice_id}/approve", response_model=Invoice)
async def approve_invoice(invoice_id: str, approved_by: UUID | None = None) -> Invoice:
    """Approve invoice."""
    try:
        invoice_uuid = UUID(invoice_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid invoice ID format")

    # TODO: Get approved_by from authentication context
    if approved_by is None:
        # For now, use a placeholder UUID
        approved_by = UUID("00000000-0000-0000-0000-000000000001")

    invoice = await InvoiceRepository.approve(invoice_uuid, approved_by)

    if not invoice:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invoice not found")

    return invoice


@router.get("/invoices/{invoice_id}/export")
async def export_invoice(invoice_id: str, format: str = "json") -> dict:
    """Export invoice data."""
    try:
        invoice_uuid = UUID(invoice_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid invoice ID format")

    invoice = await InvoiceRepository.get_by_id(invoice_uuid)

    if not invoice:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invoice not found")

    if format == "json":
        return invoice.model_dump()
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported export format: {format}. Supported formats: json",
        )

