"""Invoice models."""

from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class InvoiceLineItem(BaseModel):
    """Invoice line item model."""

    name: str
    unit: str Optional[| None] = None
    quantity: Decimal Optional[| None] = None
    unit_price: int Optional[| None] = None  # Amount in VND (smallest unit)
    amount: int Optional[| None] = None  # Amount in VND (smallest unit)
    line_number: int Optional[| None] = None


class InvoiceBase(BaseModel):
    """Base invoice model."""

    invoice_serial: str Optional[| None] = None
    invoice_number: str Optional[| None] = None
    date: Optional[date] = None
    seller_name: str Optional[| None] = None
    seller_tax_id: str Optional[| None] = None
    seller_address: str Optional[| None] = None
    buyer_name: str Optional[| None] = None
    buyer_tax_id: str Optional[| None] = None
    buyer_address: str Optional[| None] = None
    total_amount_pre_tax: int Optional[| None] = None  # Amount in VND
    tax_rate: Decimal Optional[| None] = None
    tax_amount: int Optional[| None] = None  # Amount in VND
    total_amount: int Optional[| None] = None  # Amount in VND
    status: str = "PENDING"
    confidence_score: Decimal Optional[| None] = None
    ocr_text: str Optional[| None] = None
    extracted_data: dict[str, Any] Optional[| None] = None
    image_url: str Optional[| None] = None
    image_path: str Optional[| None] = None


class InvoiceCreate(InvoiceBase):
    """Invoice creation model."""

    created_by: UUID Optional[| None] = None


class InvoiceUpdate(BaseModel):
    """Invoice update model."""

    invoice_serial: str Optional[| None] = None
    invoice_number: str Optional[| None] = None
    date: Optional[date] = None
    seller_name: str Optional[| None] = None
    seller_tax_id: str Optional[| None] = None
    seller_address: str Optional[| None] = None
    buyer_name: str Optional[| None] = None
    buyer_tax_id: str Optional[| None] = None
    buyer_address: str Optional[| None] = None
    total_amount_pre_tax: int Optional[| None] = None
    tax_rate: Decimal Optional[| None] = None
    tax_amount: int Optional[| None] = None
    total_amount: int Optional[| None] = None
    status: str Optional[| None] = None
    confidence_score: Decimal Optional[| None] = None
    approved_by: UUID Optional[| None] = None


class Invoice(InvoiceBase):
    """Invoice model."""

    id: UUID
    created_at: datetime
    updated_at: datetime
    created_by: UUID Optional[| None] = None
    approved_by: UUID Optional[| None] = None
    approved_at: datetime Optional[| None] = None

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

