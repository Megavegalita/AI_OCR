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
    """
    Get or create VietOCR predictor instance.
    
    Optimized for GPU/MPS utilization:
    - Automatically detects and uses CUDA (NVIDIA) or MPS (Apple Silicon)
    - Disables beamsearch for faster inference
    - Uses pretrained=False to reduce memory footprint
    """
    global _vietocr_predictor
    if _vietocr_predictor is None:
        try:
            from vietocr.tool.predictor import Predictor
            from vietocr.tool.config import Cfg

            # Always try to use GPU/MPS if available (optimized for performance)
            device = _detect_gpu_device()
            
            logger.info(f"Initializing VietOCR Hybrid with device: {device} (GPU/MPS optimized)")

            # Load VietOCR config
            config = Cfg.load_config_from_name('vgg_transformer')
            config['device'] = device
            
            # Optimize for GPU/MPS performance
            config['cnn']['pretrained'] = False  # Reduce memory footprint
            config['predictor']['beamsearch'] = False  # Faster inference, better GPU utilization
            
            # Additional optimizations for GPU
            if device != 'cpu':
                # Enable optimizations for GPU/MPS
                import torch
                if device == 'cuda':
                    torch.backends.cudnn.benchmark = True  # Optimize CUDA operations
                elif device == 'mps':
                    # MPS optimizations are handled automatically by PyTorch
                    pass

            _vietocr_predictor = Predictor(config)
            logger.info(f"VietOCR Hybrid initialized successfully on {device} (GPU/MPS optimized)")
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
            # PaddleOCR v2+ uses predict() and returns OCRResult object
            # Old format: [[bbox_coords, (text, confidence)], ...]
            # New format: OCRResult with dt_polys, rec_texts, rec_scores, rec_polys
            detection_polys = None
            
            try:
                # Try new API first (predict method)
                detection_result = ocr_detector.predict(image_path_str)
                
                # Check if it's new format (OCRResult object)
                if detection_result and len(detection_result) > 0:
                    ocr_result = detection_result[0]
                    
                    # Check if it has new format attributes
                    if hasattr(ocr_result, 'dt_polys') or (isinstance(ocr_result, dict) and 'dt_polys' in ocr_result):
                        # New format: use dt_polys for detection, rec_polys for recognition
                        if isinstance(ocr_result, dict):
                            dt_polys = ocr_result.get('dt_polys', [])
                            rec_polys = ocr_result.get('rec_polys', [])
                        else:
                            dt_polys = getattr(ocr_result, 'dt_polys', [])
                            rec_polys = getattr(ocr_result, 'rec_polys', [])
                        
                        # Use detection polygons (dt_polys) for cropping, fallback to rec_polys
                        detection_polys = dt_polys if dt_polys else rec_polys
                        
                        if detection_polys:
                            logger.info(f"Using PaddleOCR v2+ format: {len(detection_polys)} polygons detected")
                        else:
                            logger.warning("PaddleOCR v2+ returned empty polygons")
                    else:
                        # Old format, try ocr method
                        raise AttributeError("Not new format")
                else:
                    raise AttributeError("No result")
            except (AttributeError, TypeError, Exception) as e:
                # Fallback to old API (ocr method)
                logger.info(f"Falling back to old PaddleOCR API: {e}")
                try:
                    detection_result = ocr_detector.ocr(image_path_str, cls=False)
                except TypeError:
                    # Some versions don't support cls parameter
                    detection_result = ocr_detector.ocr(image_path_str)
                
                # Old format processing
                if detection_result and detection_result[0]:
                    # Convert old format to list of bboxes
                    old_format_bboxes = []
                    for line in detection_result[0]:
                        if line and len(line) >= 1 and isinstance(line[0], list):
                            old_format_bboxes.append(line[0])
                    detection_polys = old_format_bboxes if old_format_bboxes else None
                    if detection_polys:
                        logger.info(f"Using PaddleOCR old format: {len(detection_polys)} bboxes detected")
                    else:
                        logger.warning("PaddleOCR old format returned empty bboxes")

            text_lines: list[OCRTextLine] = []
            full_text_parts: list[str] = []

            if detection_polys:
                # Process all text regions in parallel for better GPU utilization
                # Batch process cropped images to maximize GPU throughput
                cropped_regions = []
                bbox_list = []
                
                # First pass: extract and validate all bounding boxes
                for i, bbox_coords in enumerate(detection_polys):
                    if bbox_coords is None:
                        continue
                    
                    try:
                        x_coords = []
                        y_coords = []
                        
                        # Handle numpy array or list
                        if hasattr(bbox_coords, 'tolist'):
                            bbox_coords = bbox_coords.tolist()
                        
                        # Extract coordinates
                        if isinstance(bbox_coords, (list, tuple)):
                            for coord in bbox_coords:
                                if isinstance(coord, (list, tuple)) and len(coord) >= 2:
                                    try:
                                        x_coords.append(float(coord[0]))
                                        y_coords.append(float(coord[1]))
                                    except (ValueError, TypeError, IndexError):
                                        continue
                        
                        if not x_coords or not y_coords:
                            continue
                            
                        x1, x2 = max(0, int(min(x_coords))), min(img.width, int(max(x_coords)))
                        y1, y2 = max(0, int(min(y_coords))), min(img.height, int(max(y_coords)))
                        
                        # Skip if box is too small
                        if (x2 - x1) < 10 or (y2 - y1) < 10:
                            continue

                        # Crop image region
                        cropped_img = img.crop((x1, y1, x2, y2))
                        
                        # Skip if cropped image is invalid
                        if cropped_img.size[0] == 0 or cropped_img.size[1] == 0:
                            continue
                        
                        cropped_regions.append(cropped_img)
                        bbox_list.append((x1, y1, x2, y2))
                        
                    except Exception as e:
                        logger.debug(f"Skipping bbox {i}: {e}")
                        continue
                
                # Second pass: process all cropped regions with VietOCR
                # Process sequentially (VietOCR predictor handles GPU internally)
                # GPU/MPS is automatically utilized by PyTorch/VietOCR
                for i, (cropped_img, (x1, y1, x2, y2)) in enumerate(zip(cropped_regions, bbox_list)):
                    try:
                        # Recognize with VietOCR (GPU/MPS automatically used)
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
                            logger.debug(f"Processed region {i+1}/{len(cropped_regions)}: '{text[:30]}...'")
                    except Exception as e:
                        logger.warning(f"Failed to recognize text region {i}: {e}")
                        continue
            else:
                logger.warning("No detection polygons found from PaddleOCR")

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
