"""OCR Service using VietOCR Hybrid (PaddleOCR detection + VietOCR recognition)."""

import logging
from pathlib import Path
from typing import BinaryIO

from app.models.ocr import OCRResult
from app.services.vietocr_service import VietOCRService

logger = logging.getLogger(__name__)


class OCRService:
    """OCR Service for processing invoice images using VietOCR Hybrid."""

    @staticmethod
    async def process_image(image_path: str | Path) -> OCRResult:
        """
        Process image file and extract text using VietOCR Hybrid.
        
        VietOCR Hybrid combines:
        - PaddleOCR for text detection (bounding boxes)
        - VietOCR for text recognition (Vietnamese text with high accuracy)
        
        Optimized for GPU/MPS utilization.

        Args:
            image_path: Path to image file

        Returns:
            OCRResult with extracted text and metadata
        """
        logger.info("Using VietOCR Hybrid for Vietnamese text recognition")
        return await VietOCRService.process_image(image_path)

    @staticmethod
    async def process_image_bytes(image_bytes: bytes) -> OCRResult:
        """
        Process image bytes and extract text.

        Args:
            image_bytes: Image file bytes

        Returns:
            OCRResult with extracted text and metadata
        """
        import tempfile

        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp_file:
            tmp_file.write(image_bytes)
            tmp_path = Path(tmp_file.name)

        try:
            result = await OCRService.process_image(tmp_path)
            return result
        finally:
            # Clean up temporary file
            if tmp_path.exists():
                tmp_path.unlink()
