"""Invoice models."""

from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class InvoiceLineItem(BaseModel):
    """Invoice line item model."""

    name: str
    unit: str | None = None
    quantity: Decimal | None = None
    unit_price: int | None = None  # Amount in VND (smallest unit)
    amount: int | None = None  # Amount in VND (smallest unit)
    line_number: int | None = None


class InvoiceBase(BaseModel):
    """Base invoice model."""

    invoice_serial: str | None = None
    invoice_number: str | None = None
    date: Optional[date] = None
    seller_name: str | None = None
    seller_tax_id: str | None = None
    seller_address: str | None = None
    buyer_name: str | None = None
    buyer_tax_id: str | None = None
    buyer_address: str | None = None
    total_amount_pre_tax: int | None = None  # Amount in VND
    tax_rate: Decimal | None = None
    tax_amount: int | None = None  # Amount in VND
    total_amount: int | None = None  # Amount in VND
    status: str = "PENDING"
    confidence_score: Decimal | None = None
    ocr_text: str | None = None
    extracted_data: dict[str, Any] | None = None
    image_url: str | None = None
    image_path: str | None = None


class InvoiceCreate(InvoiceBase):
    """Invoice creation model."""

    created_by: UUID | None = None


class InvoiceUpdate(BaseModel):
    """Invoice update model."""

    invoice_serial: str | None = None
    invoice_number: str | None = None
    date: Optional[date] = None
    seller_name: str | None = None
    seller_tax_id: str | None = None
    seller_address: str | None = None
    buyer_name: str | None = None
    buyer_tax_id: str | None = None
    buyer_address: str | None = None
    total_amount_pre_tax: int | None = None
    tax_rate: Decimal | None = None
    tax_amount: int | None = None
    total_amount: int | None = None
    status: str | None = None
    confidence_score: Decimal | None = None
    approved_by: UUID | None = None


class Invoice(InvoiceBase):
    """Invoice model."""

    id: UUID
    created_at: datetime
    updated_at: datetime
    created_by: UUID | None = None
    approved_by: UUID | None = None
    approved_at: datetime | None = None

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

