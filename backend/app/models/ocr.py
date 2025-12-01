"""OCR result models."""

from decimal import Decimal
from typing import Any

from pydantic import BaseModel


class BoundingBox(BaseModel):
    """Bounding box model."""

    x1: int
    y1: int
    x2: int
    y2: int


class OCRTextLine(BaseModel):
    """OCR text line model."""

    text: str
    confidence: Decimal
    bbox: BoundingBox | None = None


class OCRResult(BaseModel):
    """OCR result model."""

    text: str
    lines: list[OCRTextLine]
    confidence: Decimal
    processing_time_ms: int | None = None
    metadata: dict[str, Any] | None = None

