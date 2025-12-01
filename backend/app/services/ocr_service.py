"""OCR Service using PaddleOCR."""

import logging
from pathlib import Path
from typing import BinaryIO

from app.models.ocr import BoundingBox, OCRResult, OCRTextLine
from app.config import get_settings
from app.services.ocr_postprocess import OCRPostProcessor

logger = logging.getLogger(__name__)
settings = get_settings()

# PaddleOCR will be imported lazily to handle import errors gracefully
_paddleocr_instance = None


def _get_paddleocr():
    """Get or create PaddleOCR instance."""
    global _paddleocr_instance
    if _paddleocr_instance is None:
        try:
            from paddleocr import PaddleOCR

            # For Vietnamese, use 'ch' (Chinese) model which supports Vietnamese characters better
            # or use 'vi' if available, otherwise fallback to 'ch'
            lang = settings.ocr_lang
            if lang == 'vi':
                # Chinese model typically works better for Vietnamese than Latin
                # as it supports similar character sets
                lang = 'ch'
                logger.info("Using Chinese model for Vietnamese OCR (better character support)")

            _paddleocr_instance = PaddleOCR(
                use_angle_cls=settings.ocr_use_angle_cls,
                lang=lang,
                use_gpu=settings.ocr_use_gpu,
                det_limit_side_len=settings.ocr_det_limit_side_len,
                show_log=False,  # Reduce log noise
            )
            logger.info(f"PaddleOCR initialized successfully with lang={lang}")
        except ImportError:
            logger.error("PaddleOCR not installed. Please install it: pip install paddleocr")
            raise
        except Exception as e:
            logger.error(f"Failed to initialize PaddleOCR: {e}")
            raise
    return _paddleocr_instance


class OCRService:
    """OCR Service for processing invoice images."""

    @staticmethod
    async def process_image(image_path: str | Path) -> OCRResult:
        """
        Process image file and extract text.

        Args:
            image_path: Path to image file

        Returns:
            OCRResult with extracted text and metadata
        """
        import time

        start_time = time.time()

        try:
            ocr = _get_paddleocr()
            image_path_str = str(image_path)

            # Process image
            result = ocr.ocr(image_path_str, cls=settings.ocr_use_angle_cls)

            # Parse results
            text_lines: list[OCRTextLine] = []
            full_text_parts: list[str] = []

            if result and result[0]:
                for line in result[0]:
                    if line:
                        bbox_coords, (text, confidence) = line
                        # Convert bbox to BoundingBox model
                        bbox = BoundingBox(
                            x1=int(bbox_coords[0][0]),
                            y1=int(bbox_coords[0][1]),
                            x2=int(bbox_coords[2][0]),
                            y2=int(bbox_coords[2][1]),
                        )
                        text_line = OCRTextLine(text=text, confidence=confidence, bbox=bbox)
                        text_lines.append(text_line)
                        full_text_parts.append(text)

            full_text = "\n".join(full_text_parts)
            
            # Post-process text to improve Vietnamese recognition
            processed_text = OCRPostProcessor.post_process(full_text)
            
            # Update text lines with processed text (keep original for reference)
            processed_lines = []
            processed_parts = processed_text.split("\n")
            for i, line in enumerate(text_lines):
                if i < len(processed_parts):
                    # Create new line with processed text
                    processed_line = OCRTextLine(
                        text=processed_parts[i],
                        confidence=line.confidence,
                        bbox=line.bbox,
                    )
                    processed_lines.append(processed_line)
                else:
                    processed_lines.append(line)
            
            avg_confidence = sum(line.confidence for line in text_lines) / len(text_lines) if text_lines else 0.0

            processing_time_ms = int((time.time() - start_time) * 1000)

            return OCRResult(
                text=processed_text,
                lines=processed_lines,
                confidence=avg_confidence,
                processing_time_ms=processing_time_ms,
                metadata={
                    "image_path": image_path_str,
                    "original_text": full_text,  # Keep original for reference
                },
            )

        except Exception as e:
            logger.error(f"OCR processing failed: {e}")
            raise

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
        from pathlib import Path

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

