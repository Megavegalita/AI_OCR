"""Validation Service for invoice data."""

import logging
import re
from decimal import Decimal
from typing import Any

from app.models.invoice import InvoiceBase

logger = logging.getLogger(__name__)


class ValidationResult:
    """Validation result model."""

    def __init__(
        self,
        is_valid: bool,
        errors: list[str],
        warnings: list[str],
        confidence_score: float,
    ):
        """Initialize validation result."""
        self.is_valid = is_valid
        self.errors = errors
        self.warnings = warnings
        self.confidence_score = confidence_score


class ValidationService:
    """Service for validating invoice data."""

    @staticmethod
    def validate_invoice(invoice_data: dict[str, Any]) -> ValidationResult:
        """
        Validate invoice data.

        Args:
            invoice_data: Invoice data dictionary

        Returns:
            ValidationResult with validation status and errors
        """
        errors: list[str] = []
        warnings: list[str] = []

        # Validate tax ID
        if invoice_data.get("seller_tax_id"):
            if not ValidationService.validate_tax_id(invoice_data["seller_tax_id"]):
                errors.append("Invalid seller tax ID format")

        if invoice_data.get("buyer_tax_id"):
            if not ValidationService.validate_tax_id(invoice_data["buyer_tax_id"]):
                errors.append("Invalid buyer tax ID format")

        # Validate totals
        if not ValidationService.validate_totals(invoice_data):
            errors.append("Total amount calculation is incorrect")

        # Validate required fields
        required_fields = ["invoice_number", "date", "seller_name", "total_amount"]
        for field in required_fields:
            if not invoice_data.get(field):
                warnings.append(f"Missing required field: {field}")

        # Calculate confidence score
        confidence_score = ValidationService.calculate_confidence(invoice_data)

        is_valid = len(errors) == 0

        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            confidence_score=confidence_score,
        )

    @staticmethod
    def validate_tax_id(tax_id: str) -> bool:
        """
        Validate Vietnamese tax ID format.

        Args:
            tax_id: Tax ID string

        Returns:
            True if valid, False otherwise
        """
        if not tax_id:
            return False

        # Vietnamese tax ID: 10 digits
        pattern = r"^\d{10}$"
        return bool(re.match(pattern, tax_id))

    @staticmethod
    def validate_totals(invoice_data: dict[str, Any]) -> bool:
        """
        Validate that totals are correct.

        Args:
            invoice_data: Invoice data dictionary

        Returns:
            True if totals are correct, False otherwise
        """
        total_amount = invoice_data.get("total_amount")
        total_amount_pre_tax = invoice_data.get("total_amount_pre_tax")
        tax_amount = invoice_data.get("tax_amount")

        if total_amount is None:
            return False

        # If we have pre_tax and tax_amount, verify calculation
        if total_amount_pre_tax is not None and tax_amount is not None:
            calculated_total = total_amount_pre_tax + tax_amount
            # Allow small rounding differences (1 VND)
            return abs(total_amount - calculated_total) <= 1

        # If we only have total_amount, it's valid
        return True

    @staticmethod
    def calculate_confidence(invoice_data: dict[str, Any]) -> float:
        """
        Calculate confidence score for invoice data.

        Args:
            invoice_data: Invoice data dictionary

        Returns:
            Confidence score between 0.0 and 1.0
        """
        score = 0.0
        max_score = 0.0

        # Required fields (weight: 0.3)
        required_fields = {
            "invoice_number": 0.05,
            "date": 0.05,
            "seller_name": 0.05,
            "seller_tax_id": 0.05,
            "total_amount": 0.1,
        }
        for field, weight in required_fields.items():
            max_score += weight
            if invoice_data.get(field):
                score += weight

        # Optional but important fields (weight: 0.3)
        optional_fields = {
            "buyer_name": 0.1,
            "buyer_tax_id": 0.1,
            "invoice_serial": 0.05,
            "tax_rate": 0.05,
        }
        for field, weight in optional_fields.items():
            max_score += weight
            if invoice_data.get(field):
                score += weight

        # Validation checks (weight: 0.4)
        validation_weight = 0.4
        max_score += validation_weight

        # Tax ID validation
        if invoice_data.get("seller_tax_id") and ValidationService.validate_tax_id(invoice_data["seller_tax_id"]):
            score += validation_weight * 0.3

        # Totals validation
        if ValidationService.validate_totals(invoice_data):
            score += validation_weight * 0.4

        # Line items (weight: 0.3)
        if invoice_data.get("line_items") and len(invoice_data["line_items"]) > 0:
            score += validation_weight * 0.3

        # Normalize to 0.0-1.0 range
        if max_score > 0:
            confidence = min(score / max_score, 1.0)
        else:
            confidence = 0.0

        return round(confidence, 2)

