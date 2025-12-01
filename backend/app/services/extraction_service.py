"""Extraction Service for normalizing LLM extracted data."""

import logging
from datetime import datetime
from decimal import Decimal
from typing import Any

from dateutil import parser as date_parser

from app.models.invoice import InvoiceLineItem

logger = logging.getLogger(__name__)


class ExtractionService:
    """Service for parsing and normalizing extracted data."""

    @staticmethod
    def normalize_data(raw_data: dict[str, Any]) -> dict[str, Any]:
        """
        Normalize extracted data from LLM.

        Args:
            raw_data: Raw data from LLM

        Returns:
            Normalized data dictionary
        """
        normalized: dict[str, Any] = {}

        # Normalize date
        if raw_data.get("date"):
            normalized["date"] = ExtractionService._normalize_date(raw_data["date"])

        # Normalize amounts (convert to integers in VND smallest unit)
        amount_fields = ["total_amount_pre_tax", "tax_amount", "total_amount"]
        for field in amount_fields:
            if raw_data.get(field):
                normalized[field] = ExtractionService._normalize_amount(raw_data[field])

        # Normalize tax rate
        if raw_data.get("tax_rate"):
            normalized["tax_rate"] = ExtractionService._normalize_tax_rate(raw_data["tax_rate"])

        # Normalize line items
        if raw_data.get("line_items"):
            normalized["line_items"] = ExtractionService._normalize_line_items(raw_data["line_items"])

        # Copy other fields as-is
        other_fields = [
            "invoice_serial",
            "invoice_number",
            "seller_name",
            "seller_tax_id",
            "seller_address",
            "buyer_name",
            "buyer_tax_id",
            "buyer_address",
        ]
        for field in other_fields:
            if raw_data.get(field):
                normalized[field] = raw_data[field]

        return normalized

    @staticmethod
    def _normalize_date(date_value: Any) -> str | None:
        """Normalize date to YYYY-MM-DD format."""
        if not date_value:
            return None

        try:
            if isinstance(date_value, str):
                # Try to parse date string
                parsed_date = date_parser.parse(date_value)
                return parsed_date.strftime("%Y-%m-%d")
            elif isinstance(date_value, datetime):
                return date_value.strftime("%Y-%m-%d")
        except Exception as e:
            logger.warning(f"Failed to normalize date {date_value}: {e}")
            return None

        return None

    @staticmethod
    def _normalize_amount(amount_value: Any) -> int | None:
        """Normalize amount to integer (VND smallest unit)."""
        if amount_value is None:
            return None

        try:
            if isinstance(amount_value, (int, float)):
                # Assume it's already in VND
                return int(amount_value)
            elif isinstance(amount_value, str):
                # Remove commas, spaces, and currency symbols
                cleaned = amount_value.replace(",", "").replace(" ", "").replace("VND", "").replace("đ", "")
                return int(float(cleaned))
        except Exception as e:
            logger.warning(f"Failed to normalize amount {amount_value}: {e}")
            return None

        return None

    @staticmethod
    def _normalize_tax_rate(tax_rate_value: Any) -> Decimal | None:
        """Normalize tax rate to Decimal."""
        if tax_rate_value is None:
            return None

        try:
            if isinstance(tax_rate_value, (int, float)):
                return Decimal(str(tax_rate_value))
            elif isinstance(tax_rate_value, str):
                # Remove % sign if present
                cleaned = tax_rate_value.replace("%", "").strip()
                return Decimal(cleaned)
        except Exception as e:
            logger.warning(f"Failed to normalize tax rate {tax_rate_value}: {e}")
            return None

        return None

    @staticmethod
    def _normalize_line_items(line_items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Normalize line items."""
        normalized_items = []

        for idx, item in enumerate(line_items):
            normalized_item: dict[str, Any] = {
                "line_number": idx + 1,
            }

            if item.get("name"):
                normalized_item["name"] = str(item["name"])

            if item.get("unit"):
                normalized_item["unit"] = str(item["unit"])

            if item.get("quantity"):
                normalized_item["quantity"] = ExtractionService._normalize_quantity(item["quantity"])

            if item.get("unit_price"):
                normalized_item["unit_price"] = ExtractionService._normalize_amount(item["unit_price"])

            if item.get("amount"):
                normalized_item["amount"] = ExtractionService._normalize_amount(item["amount"])

            normalized_items.append(normalized_item)

        return normalized_items

    @staticmethod
    def _normalize_quantity(quantity_value: Any) -> Decimal | None:
        """Normalize quantity to Decimal."""
        if quantity_value is None:
            return None

        try:
            if isinstance(quantity_value, (int, float)):
                return Decimal(str(quantity_value))
            elif isinstance(quantity_value, str):
                return Decimal(quantity_value.replace(",", ""))
        except Exception as e:
            logger.warning(f"Failed to normalize quantity {quantity_value}: {e}")
            return None

        return None

