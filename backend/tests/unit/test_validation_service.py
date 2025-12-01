"""Unit tests for Validation Service."""

import pytest

from app.services.validation_service import ValidationService


def test_validate_tax_id():
    """Test tax ID validation."""
    # Valid tax IDs
    assert ValidationService.validate_tax_id("0123456789") is True
    assert ValidationService.validate_tax_id("9876543210") is True

    # Invalid tax IDs
    assert ValidationService.validate_tax_id("123") is False
    assert ValidationService.validate_tax_id("01234567890") is False
    assert ValidationService.validate_tax_id("abc1234567") is False
    assert ValidationService.validate_tax_id("") is False
    assert ValidationService.validate_tax_id(None) is False


def test_validate_totals():
    """Test totals validation."""
    # Valid totals
    assert ValidationService.validate_totals({
        "total_amount": 110000,
        "total_amount_pre_tax": 100000,
        "tax_amount": 10000,
    }) is True

    # Invalid totals
    assert ValidationService.validate_totals({
        "total_amount": 110000,
        "total_amount_pre_tax": 100000,
        "tax_amount": 5000,
    }) is False

    # Missing total_amount
    assert ValidationService.validate_totals({
        "total_amount_pre_tax": 100000,
        "tax_amount": 10000,
    }) is False

    # Only total_amount (valid)
    assert ValidationService.validate_totals({
        "total_amount": 110000,
    }) is True


def test_calculate_confidence():
    """Test confidence score calculation."""
    # High confidence invoice
    high_confidence_data = {
        "invoice_number": "0001234",
        "date": "2025-01-01",
        "seller_name": "Test Company",
        "seller_tax_id": "0123456789",
        "total_amount": 110000,
        "buyer_name": "Buyer Company",
        "buyer_tax_id": "9876543210",
        "invoice_serial": "01GTKT",
        "tax_rate": 10.0,
        "line_items": [{"name": "Item 1", "amount": 100000}],
    }

    result = ValidationService.calculate_confidence(high_confidence_data)
    assert 0.0 <= result <= 1.0
    assert result > 0.8  # Should be high confidence

    # Low confidence invoice
    low_confidence_data = {
        "invoice_number": None,
        "date": None,
    }

    result = ValidationService.calculate_confidence(low_confidence_data)
    assert 0.0 <= result <= 1.0
    assert result < 0.3  # Should be low confidence


def test_validate_invoice():
    """Test invoice validation."""
    # Valid invoice
    valid_invoice = {
        "invoice_number": "0001234",
        "date": "2025-01-01",
        "seller_name": "Test Company",
        "seller_tax_id": "0123456789",
        "total_amount": 110000,
        "total_amount_pre_tax": 100000,
        "tax_amount": 10000,
    }

    result = ValidationService.validate_invoice(valid_invoice)
    assert result.is_valid is True
    assert len(result.errors) == 0
    assert result.confidence_score > 0.0

    # Invalid invoice
    invalid_invoice = {
        "invoice_number": "0001234",
        "seller_tax_id": "invalid",
        "total_amount": 110000,
        "total_amount_pre_tax": 100000,
        "tax_amount": 5000,  # Wrong calculation
    }

    result = ValidationService.validate_invoice(invalid_invoice)
    assert result.is_valid is False
    assert len(result.errors) > 0

