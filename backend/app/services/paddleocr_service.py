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

            # PaddleOCR v2+ returns OCRResult object (dict-like), not list of lists
            try:
                ocr_result_raw = ocr.ocr(image_path_str)
            except Exception as e:
                logger.warning(f"PaddleOCR ocr() failed: {e}, trying predict()")
                try:
                    ocr_result_raw = ocr.predict(image_path_str)
                except Exception as e2:
                    logger.error(f"PaddleOCR predict() also failed: {e2}")
                    raise

            # Parse results - handle both old and new formats
            text_lines: list[OCRTextLine] = []
            full_text_parts: list[str] = []

            if not ocr_result_raw or len(ocr_result_raw) == 0:
                logger.warning("PaddleOCR returned empty result")
            else:
                ocr_result = ocr_result_raw[0]
                
                # OCRResult is dict-like object with get() method
                # Access rec_texts, rec_polys, rec_scores directly
                texts = ocr_result.get('rec_texts') if hasattr(ocr_result, 'get') else None
                polys = ocr_result.get('rec_polys') if hasattr(ocr_result, 'get') else None
                scores = ocr_result.get('rec_scores') if hasattr(ocr_result, 'get') else None
                
                # Fallback: try direct attribute access
                if not texts:
                    texts = getattr(ocr_result, 'rec_texts', None) or getattr(ocr_result, 'texts', None)
                if not polys:
                    polys = getattr(ocr_result, 'rec_polys', None) or getattr(ocr_result, 'polys', None) or getattr(ocr_result, 'dt_polys', None)
                if not scores:
                    scores = getattr(ocr_result, 'rec_scores', None) or getattr(ocr_result, 'scores', None)
                
                # New format: OCRResult object with rec_texts, rec_polys, rec_scores
                if texts and polys:
                    logger.info(f"Using PaddleOCR new format (OCRResult): {len(texts)} texts detected")
                    
                    for i, (text, poly) in enumerate(zip(texts, polys)):
                        try:
                            # Get confidence score if available
                            confidence = float(scores[i]) if scores and i < len(scores) else 0.95
                            
                            # Convert poly to list if needed (numpy array or list)
                            if hasattr(poly, 'tolist'):
                                poly_list = poly.tolist()
                            elif isinstance(poly, (list, tuple)):
                                poly_list = list(poly)
                            elif hasattr(poly, '__iter__'):
                                poly_list = [list(coord) for coord in poly]
                            else:
                                logger.warning(f"Unexpected poly type: {type(poly)}")
                                continue
                            
                            # Extract coordinates from poly_list
                            x_coords = []
                            y_coords = []
                            for coord in poly_list:
                                if isinstance(coord, (list, tuple)) and len(coord) >= 2:
                                    try:
                                        x_coords.append(float(coord[0]))
                                        y_coords.append(float(coord[1]))
                                    except (ValueError, TypeError, IndexError):
                                        continue
                            
                            if x_coords and y_coords and text and str(text).strip():
                                bbox = BoundingBox(
                                    x1=int(min(x_coords)),
                                    y1=int(min(y_coords)),
                                    x2=int(max(x_coords)),
                                    y2=int(max(y_coords)),
                                )
                                
                                text_line = OCRTextLine(
                                    text=str(text).strip(),
                                    confidence=confidence,
                                    bbox=bbox,
                                )
                                text_lines.append(text_line)
                                full_text_parts.append(str(text).strip())
                        except Exception as e:
                            logger.warning(f"Failed to parse text line {i}: {e}")
                            continue
                
                # Old format: list of [bbox, (text, confidence)]
                elif isinstance(ocr_result, list):
                    logger.info(f"Using PaddleOCR old format: {len(ocr_result)} lines detected")
                    for line in ocr_result:
                        if not line or not isinstance(line, list) or len(line) < 2:
                            continue
                        
                        try:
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
                            
                            if not text or not str(text).strip():
                                continue
                            
                            # Convert bbox to BoundingBox
                            if isinstance(bbox_coords, list) and len(bbox_coords) >= 4:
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
                        except Exception as e:
                            logger.warning(f"Failed to parse line: {e}")
                            continue
                else:
                    logger.warning(f"Unexpected result format: {type(ocr_result)}, cannot extract text")
                    logger.debug(f"OCRResult attributes: {[x for x in dir(ocr_result) if not x.startswith('_')][:20]}")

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
