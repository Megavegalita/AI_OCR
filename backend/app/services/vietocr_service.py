"""VietOCR Service for Vietnamese text recognition."""

import logging
from pathlib import Path
from typing import Optional

from app.models.ocr import BoundingBox, OCRResult, OCRTextLine
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# VietOCR predictor instance
_vietocr_predictor = None


def _detect_gpu_device():
    """
    Detect available GPU device for PyTorch.
    
    Returns:
        str: Device string ('cuda', 'mps', or 'cpu')
    """
    try:
        import torch
        
        # Check for CUDA (NVIDIA GPU)
        if torch.cuda.is_available():
            device_count = torch.cuda.device_count()
            logger.info(f"CUDA GPU detected: {device_count} device(s)")
            return 'cuda'
        
        # Check for MPS (Apple Silicon GPU)
        if hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
            logger.info("Apple Silicon GPU (MPS) detected")
            return 'mps'
        
        logger.info("No GPU available, using CPU")
        return 'cpu'
    except ImportError:
        logger.warning("PyTorch not available, using CPU")
        return 'cpu'
    except Exception as e:
        logger.warning(f"GPU detection failed: {e}, using CPU")
        return 'cpu'


def _get_vietocr_predictor():
    """Get or create VietOCR predictor instance."""
    global _vietocr_predictor
    if _vietocr_predictor is None:
        try:
            from vietocr.tool.predictor import Predictor
            from vietocr.tool.config import Cfg

            # Detect GPU device
            if settings.ocr_use_gpu:
                device = _detect_gpu_device()
            else:
                device = 'cpu'
            
            logger.info(f"Initializing VietOCR with device: {device}")

            # Load VietOCR config
            config = Cfg.load_config_from_name('vgg_transformer')
            config['device'] = device
            config['cnn']['pretrained'] = False
            config['predictor']['beamsearch'] = False

            _vietocr_predictor = Predictor(config)
            logger.info(f"VietOCR initialized successfully on {device}")
        except ImportError:
            logger.error("VietOCR not installed. Please install it: pip install vietocr")
            raise
        except Exception as e:
            logger.error(f"Failed to initialize VietOCR: {e}")
            raise
    return _vietocr_predictor


class VietOCRService:
    """VietOCR Service for Vietnamese text recognition."""

    @staticmethod
    async def process_image(image_path: str | Path) -> OCRResult:
        """
        Process image using hybrid approach: PaddleOCR for detection, VietOCR for recognition.

        Args:
            image_path: Path to image file

        Returns:
            OCRResult with extracted text and metadata
        """
        import time
        from PIL import Image

        start_time = time.time()
        image_path_str = str(image_path)

        try:
            # Get VietOCR predictor
            predictor = _get_vietocr_predictor()
            img = Image.open(image_path_str)

            # Use PaddleOCR for text detection (get bounding boxes)
            # This hybrid approach: PaddleOCR detection + VietOCR recognition
            # Tận dụng GPU tối đa với parallel processing
            from paddleocr import PaddleOCR

            # Initialize PaddleOCR for detection only
            # Use minimal parameters for compatibility with newer versions
            try:
                # Try with lang parameter first
                ocr_detector = PaddleOCR(lang='ch')
            except (TypeError, ValueError) as e:
                # Fallback for newer API (may not support lang parameter)
                try:
                    ocr_detector = PaddleOCR()
                except Exception as e2:
                    logger.warning(f"PaddleOCR init failed: {e2}")
                    raise

            # Detect text regions
            # PaddleOCR returns: [[bbox_coords, (text, confidence)], ...]
            try:
                detection_result = ocr_detector.ocr(image_path_str, cls=False)
            except TypeError:
                # Some versions don't support cls parameter
                detection_result = ocr_detector.ocr(image_path_str)

            text_lines: list[OCRTextLine] = []
            full_text_parts: list[str] = []

            if detection_result and detection_result[0]:
                # For each detected text box, use VietOCR for recognition
                # PaddleOCR format: [[bbox_coords, (text, confidence)], ...]
                # bbox_coords: [[x1, y1], [x2, y2], [x3, y3], [x4, y4]]
                for line in detection_result[0]:
                    if line and len(line) >= 1:
                        # Handle different PaddleOCR output formats
                        if isinstance(line[0], list) and len(line[0]) > 0:
                            # Standard format: bbox is list of [x, y] pairs
                            bbox_coords = line[0]
                            
                            # Extract coordinates safely
                            try:
                                x_coords = []
                                y_coords = []
                                for coord in bbox_coords:
                                    if isinstance(coord, (list, tuple)) and len(coord) >= 2:
                                        try:
                                            x_coords.append(float(coord[0]))
                                            y_coords.append(float(coord[1]))
                                        except (ValueError, TypeError):
                                            continue
                                
                                if not x_coords or not y_coords:
                                    continue
                                    
                                x1, x2 = max(0, int(min(x_coords))), min(img.width, int(max(x_coords)))
                                y1, y2 = max(0, int(min(y_coords))), min(img.height, int(max(y_coords)))
                            except (ValueError, TypeError, IndexError) as e:
                                logger.warning(f"Failed to parse bbox coordinates: {e}, skipping")
                                continue
                        else:
                            # Unexpected format, skip
                            logger.warning(f"Unexpected bbox format: {type(line[0])}, skipping")
                            continue

                        # Skip if box is too small
                        if (x2 - x1) < 10 or (y2 - y1) < 10:
                            continue

                        # Crop image region
                        try:
                            cropped_img = img.crop((x1, y1, x2, y2))

                            # Recognize with VietOCR
                            text = predictor.predict(cropped_img)

                            if text and text.strip():
                                bbox = BoundingBox(x1=x1, y1=y1, x2=x2, y2=y2)
                                text_line = OCRTextLine(
                                    text=text,
                                    confidence=0.95,  # VietOCR doesn't provide confidence scores
                                    bbox=bbox,
                                )
                                text_lines.append(text_line)
                                full_text_parts.append(text)
                        except Exception as crop_error:
                            logger.warning(f"Failed to process text region: {crop_error}")
                            continue

            if text_lines:
                full_text = "\n".join(full_text_parts)
                avg_confidence = 0.95  # VietOCR default confidence

                processing_time_ms = int((time.time() - start_time) * 1000)

                return OCRResult(
                    text=full_text,
                    lines=text_lines,
                    confidence=avg_confidence,
                    processing_time_ms=processing_time_ms,
                    metadata={"image_path": image_path_str, "engine": "vietocr_hybrid"},
                )
            else:
                raise ValueError("No text detected in image")

        except Exception as e:
            logger.error(f"VietOCR processing failed: {e}")
            raise
