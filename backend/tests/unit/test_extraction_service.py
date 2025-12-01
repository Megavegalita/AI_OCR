"""Unit tests for Extraction Service."""

import pytest

from app.services.extraction_service import ExtractionService


def test_normalize_date():
    """Test date normalization."""
    # Various date formats
    assert ExtractionService._normalize_date("2025-01-15") == "2025-01-15"
    assert ExtractionService._normalize_date("15/01/2025") is not None
    assert ExtractionService._normalize_date("2025-01-15T10:30:00") == "2025-01-15"
    assert ExtractionService._normalize_date(None) is None
    assert ExtractionService._normalize_date("invalid") is None


def test_normalize_amount():
    """Test amount normalization."""
    # Integer amounts
    assert ExtractionService._normalize_amount(100000) == 100000
    assert ExtractionService._normalize_amount(100000.0) == 100000

    # String amounts
    assert ExtractionService._normalize_amount("100000") == 100000
    assert ExtractionService._normalize_amount("100,000") == 100000
    assert ExtractionService._normalize_amount("100 000") == 100000
    assert ExtractionService._normalize_amount("100000 VND") == 100000
    assert ExtractionService._normalize_amount("100000đ") == 100000

    # None
    assert ExtractionService._normalize_amount(None) is None


def test_normalize_tax_rate():
    """Test tax rate normalization."""
    # Numeric values
    assert ExtractionService._normalize_tax_rate(10) == 10.0
    assert ExtractionService._normalize_tax_rate(10.0) == 10.0

    # String values
    assert ExtractionService._normalize_tax_rate("10") == 10.0
    assert ExtractionService._normalize_tax_rate("10%") == 10.0
    assert ExtractionService._normalize_tax_rate("10.5") == 10.5

    # None
    assert ExtractionService._normalize_tax_rate(None) is None


def test_normalize_data():
    """Test data normalization."""
    raw_data = {
        "invoice_number": "0001234",
        "date": "15/01/2025",
        "total_amount": "110,000",
        "total_amount_pre_tax": "100000",
        "tax_amount": "10000",
        "tax_rate": "10%",
        "seller_name": "Test Company",
        "line_items": [
            {
                "name": "Item 1",
                "quantity": "10",
                "unit_price": "10000",
                "amount": "100000",
            }
        ],
    }

    normalized = ExtractionService.normalize_data(raw_data)

    assert normalized["invoice_number"] == "0001234"
    assert normalized["date"] is not None
    assert normalized["total_amount"] == 110000
    assert normalized["total_amount_pre_tax"] == 100000
    assert normalized["tax_amount"] == 10000
    assert normalized["tax_rate"] == 10.0
    assert "line_items" in normalized
    assert len(normalized["line_items"]) == 1

