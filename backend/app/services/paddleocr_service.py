"""PaddleOCR Service - Pure PaddleOCR implementation for benchmarking."""

import logging
import time
from pathlib import Path

from app.models.ocr import BoundingBox, OCRResult, OCRTextLine
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# PaddleOCR instance
_paddleocr_instance = None


def _get_paddleocr():
    """Get or create PaddleOCR instance."""
    global _paddleocr_instance
    if _paddleocr_instance is None:
        try:
            from paddleocr import PaddleOCR

            # Use Chinese model for Vietnamese (best compatibility)
            lang = 'ch' if settings.ocr_lang == 'vi' else settings.ocr_lang
            
            # Initialize with minimal parameters for compatibility
            # Newer PaddleOCR versions don't support show_log parameter
            try:
                _paddleocr_instance = PaddleOCR(lang=lang)
            except (TypeError, ValueError):
                # Fallback for newer API (no lang parameter)
                _paddleocr_instance = PaddleOCR()
            
            logger.info(f"PaddleOCR initialized with lang={lang}")
        except ImportError:
            logger.error("PaddleOCR not installed")
            raise
        except Exception as e:
            logger.error(f"Failed to initialize PaddleOCR: {e}")
            raise
    return _paddleocr_instance


class PaddleOCRService:
    """Pure PaddleOCR Service for benchmarking."""

    @staticmethod
    async def process_image(image_path: str | Path) -> OCRResult:
        """
        Process image using PaddleOCR only (no VietOCR fallback).

        Args:
            image_path: Path to image file

        Returns:
            OCRResult with extracted text and metadata
        """
        start_time = time.time()
        image_path_str = str(image_path)

        try:
            ocr = _get_paddleocr()

            # Try old API first (ocr method)
            try:
                result = ocr.ocr(image_path_str, cls=False)
            except TypeError:
                # Some versions don't support cls parameter
                result = ocr.ocr(image_path_str)
            except AttributeError:
                # New API - use predict method
                try:
                    detection_result = ocr.predict(image_path_str)
                    if detection_result and len(detection_result) > 0:
                        ocr_result = detection_result[0]
                        # Convert new format to old format
                        if hasattr(ocr_result, 'rec_texts') and hasattr(ocr_result, 'rec_polys'):
                            texts = ocr_result.rec_texts
                            polys = ocr_result.rec_polys
                            # Convert to old format: [[bbox, (text, confidence)], ...]
                            result = [[poly.tolist() if hasattr(poly, 'tolist') else poly, 
                                      (text, 0.95)] for text, poly in zip(texts, polys)]
                            result = [result] if result else None
                        else:
                            result = None
                    else:
                        result = None
                except Exception as e:
                    logger.error(f"PaddleOCR predict failed: {e}")
                    raise

            # Parse results
            text_lines: list[OCRTextLine] = []
            full_text_parts: list[str] = []

            if result and result[0]:
                for line in result[0]:
                    if not line:
                        continue
                    
                    try:
                        # Handle different formats
                        # Old format: [bbox_coords, (text, confidence)]
                        # New format: might be different structure
                        
                        if isinstance(line, list) and len(line) >= 2:
                            bbox_coords = line[0]
                            text_info = line[1]
                            
                            # Extract text and confidence
                            if isinstance(text_info, tuple) and len(text_info) >= 2:
                                text, confidence = text_info[0], text_info[1]
                            elif isinstance(text_info, tuple) and len(text_info) == 1:
                                text, confidence = text_info[0], 0.95
                            elif isinstance(text_info, str):
                                text, confidence = text_info, 0.95
                            else:
                                text = str(text_info)
                                confidence = 0.95
                            
                            # Skip if text is empty
                            if not text or not str(text).strip():
                                continue
                            
                            # Convert bbox to BoundingBox
                            if isinstance(bbox_coords, list) and len(bbox_coords) >= 4:
                                # Extract coordinates - handle both formats
                                x_coords = []
                                y_coords = []
                                
                                for coord in bbox_coords:
                                    if isinstance(coord, (list, tuple)) and len(coord) >= 2:
                                        try:
                                            x_coords.append(float(coord[0]))
                                            y_coords.append(float(coord[1]))
                                        except (ValueError, TypeError, IndexError):
                                            continue
                                
                                if x_coords and y_coords:
                                    bbox = BoundingBox(
                                        x1=int(min(x_coords)),
                                        y1=int(min(y_coords)),
                                        x2=int(max(x_coords)),
                                        y2=int(max(y_coords)),
                                    )
                                    
                                    text_line = OCRTextLine(
                                        text=str(text).strip(),
                                        confidence=float(confidence),
                                        bbox=bbox,
                                    )
                                    text_lines.append(text_line)
                                    full_text_parts.append(str(text).strip())
                                    logger.debug(f"Parsed line: '{text[:50]}...'")
                        else:
                            logger.warning(f"Unexpected line format: {type(line)}, length: {len(line) if isinstance(line, list) else 'N/A'}")
                    except Exception as e:
                        logger.warning(f"Failed to parse line: {e}, line: {line}")
                        continue

            full_text = "\n".join(full_text_parts)
            avg_confidence = (
                sum(line.confidence for line in text_lines) / len(text_lines)
                if text_lines
                else 0.0
            )

            processing_time_ms = int((time.time() - start_time) * 1000)

            return OCRResult(
                text=full_text,
                lines=text_lines,
                confidence=avg_confidence,
                processing_time_ms=processing_time_ms,
                metadata={"image_path": image_path_str, "engine": "paddleocr"},
            )

        except Exception as e:
            logger.error(f"PaddleOCR processing failed: {e}")
            raise

