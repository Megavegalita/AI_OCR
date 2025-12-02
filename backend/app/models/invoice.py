"""Invoice models."""

from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class InvoiceLineItem(BaseModel):
    """Invoice line item model."""

    name: str
    unit: Optional[str] = None
    quantity: Optional[Decimal] = None
    unit_price: Optional[int] = None  # Amount in VND (smallest unit)
    amount: Optional[int] = None  # Amount in VND (smallest unit)
    line_number: Optional[int] = None


class InvoiceBase(BaseModel):
    """Base invoice model."""

    invoice_serial: Optional[str] = None
    invoice_number: Optional[str] = None
    date: Optional[date] = None
    seller_name: Optional[str] = None
    seller_tax_id: Optional[str] = None
    seller_address: Optional[str] = None
    buyer_name: Optional[str] = None
    buyer_tax_id: Optional[str] = None
    buyer_address: Optional[str] = None
    total_amount_pre_tax: Optional[int] = None  # Amount in VND
    tax_rate: Optional[Decimal] = None
    tax_amount: Optional[int] = None  # Amount in VND
    total_amount: Optional[int] = None  # Amount in VND
    status: str = "PENDING"
    confidence_score: Optional[Decimal] = None
    ocr_text: Optional[str] = None
    extracted_data: Optional[dict[str, Any]] = None
    image_url: Optional[str] = None
    image_path: Optional[str] = None


class InvoiceCreate(InvoiceBase):
    """Invoice creation model."""

    created_by: Optional[UUID] = None


class InvoiceUpdate(BaseModel):
    """Invoice update model."""

    invoice_serial: Optional[str] = None
    invoice_number: Optional[str] = None
    date: Optional[date] = None
    seller_name: Optional[str] = None
    seller_tax_id: Optional[str] = None
    seller_address: Optional[str] = None
    buyer_name: Optional[str] = None
    buyer_tax_id: Optional[str] = None
    buyer_address: Optional[str] = None
    total_amount_pre_tax: Optional[int] = None
    tax_rate: Optional[Decimal] = None
    tax_amount: Optional[int] = None
    total_amount: Optional[int] = None
    status: Optional[str] = None
    confidence_score: Optional[Decimal] = None
    ocr_text: Optional[str] = None
    extracted_data: Optional[dict[str, Any]] = None
    approved_by: Optional[UUID] = None


class Invoice(InvoiceBase):
    """Invoice model."""

    id: UUID
    created_at: datetime
    updated_at: datetime
    created_by: Optional[UUID] = None
    approved_by: Optional[UUID] = None
    approved_at: Optional[datetime] = None

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        """Validate status."""
        valid_statuses = ["PENDING", "PROCESSING", "COMPLETED", "REVIEW_NEEDED", "APPROVED", "REJECTED", "FAILED"]
        if v not in valid_statuses:
            raise ValueError(f"Status must be one of {valid_statuses}")
        return v

    class Config:
        """Pydantic config."""

        from_attributes = True
