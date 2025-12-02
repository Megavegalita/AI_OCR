"""OCR Service using VietOCR (primary) or PaddleOCR (fallback)."""

import logging
from pathlib import Path
from typing import BinaryIO

from app.models.ocr import BoundingBox, OCRResult, OCRTextLine
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# OCR engines will be imported lazily
_vietocr_predictor = None
_paddleocr_instance = None


_vietocr_available = None


def _check_vietocr_available():
    """Check if VietOCR is available."""
    global _vietocr_available
    if _vietocr_available is None:
        try:
            from vietocr.tool.predictor import Predictor
            from vietocr.tool.config import Cfg
            _vietocr_available = True
        except ImportError:
            _vietocr_available = False
            logger.warning("VietOCR not available, will use PaddleOCR")
    return _vietocr_available


def _get_paddleocr():
    """Get or create PaddleOCR instance (fallback)."""
    global _paddleocr_instance
    if _paddleocr_instance is None:
        try:
            from paddleocr import PaddleOCR

            lang = settings.ocr_lang
            if lang == 'vi':
                lang = 'ch'
                logger.info("Using Chinese model for Vietnamese OCR (fallback)")

            # Initialize with minimal parameters for compatibility
            # Newer PaddleOCR versions may not support all parameters
            try:
                _paddleocr_instance = PaddleOCR(
                    use_angle_cls=settings.ocr_use_angle_cls,
                    lang=lang,
                    use_gpu=settings.ocr_use_gpu,
                    det_limit_side_len=settings.ocr_det_limit_side_len,
                )
            except (TypeError, ValueError) as e:
                # Fallback: try with minimal parameters
                logger.warning(f"PaddleOCR init with full params failed: {e}, trying minimal")
                try:
                    _paddleocr_instance = PaddleOCR(lang=lang)
                except (TypeError, ValueError):
                    _paddleocr_instance = PaddleOCR()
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
        Uses VietOCR for Vietnamese, falls back to PaddleOCR if VietOCR unavailable.

        Args:
            image_path: Path to image file

        Returns:
            OCRResult with extracted text and metadata
        """
        import time

        start_time = time.time()
        image_path_str = str(image_path)

        # Try VietOCR first for Vietnamese (simple version, no PaddleOCR dependency)
        if settings.ocr_lang == 'vi' and _check_vietocr_available():
            try:
                from app.services.vietocr_service_simple import VietOCRServiceSimple
                logger.info("Using VietOCR (simple) for Vietnamese text recognition")
                result = await VietOCRServiceSimple.process_image(image_path_str)
                return result
            except Exception as e:
                logger.warning(f"VietOCR simple failed, trying hybrid approach: {e}")
                # Try hybrid approach as fallback
                try:
                    from app.services.vietocr_service import VietOCRService
                    logger.info("Using VietOCR (hybrid) for Vietnamese text recognition")
                    result = await VietOCRService.process_image(image_path_str)
                    return result
                except Exception as e2:
                    logger.warning(f"VietOCR hybrid failed, falling back to PaddleOCR: {e2}")

        # Fallback to PaddleOCR
        try:
            logger.info("Using PaddleOCR for text recognition")
            ocr = _get_paddleocr()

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
            avg_confidence = sum(line.confidence for line in text_lines) / len(text_lines) if text_lines else 0.0

            processing_time_ms = int((time.time() - start_time) * 1000)

            return OCRResult(
                text=full_text,
                lines=text_lines,
                confidence=avg_confidence,
                processing_time_ms=processing_time_ms,
                metadata={
                    "image_path": image_path_str,
                    "engine": "paddleocr",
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

