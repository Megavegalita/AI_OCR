"""VietOCR Service - Simple version using only VietOCR (no PaddleOCR dependency)."""

import logging
from pathlib import Path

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


class VietOCRServiceSimple:
    """VietOCR Service - Simple version using only VietOCR for full image recognition."""

    @staticmethod
    async def process_image(image_path: str | Path) -> OCRResult:
        """
        Process image using VietOCR directly (full image recognition).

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

            # Process entire image with VietOCR
            # NOTE: VietOCR is designed for single-line text recognition, not full-page OCR
            # When processing full-page images, it may only return a single character
            # This is a limitation of VietOCR Simple approach
            # For full-page OCR, use VietOCR Hybrid (PaddleOCR detection + VietOCR recognition)
            text = predictor.predict(img)
            
            # Log warning if result seems incomplete
            if len(text) < 10:
                logger.warning(
                    f"VietOCR Simple returned only {len(text)} character(s). "
                    "VietOCR is designed for single-line text, not full-page OCR. "
                    "Consider using VietOCR Hybrid for full-page images."
                )

            # Create a single text line result covering the whole image
            text_line = OCRTextLine(
                text=text,
                confidence=0.95,  # VietOCR doesn't provide confidence scores
                bbox=BoundingBox(x1=0, y1=0, x2=img.width, y2=img.height),
            )

            processing_time_ms = int((time.time() - start_time) * 1000)

            return OCRResult(
                text=text,
                lines=[text_line],
                confidence=0.95,
                processing_time_ms=processing_time_ms,
                metadata={"image_path": image_path_str, "engine": "vietocr_simple"},
            )

        except Exception as e:
            logger.error(f"VietOCR processing failed: {e}")
            raise

