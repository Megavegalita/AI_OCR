"""OCR Service using VietOCR for Vietnamese text."""

import logging
from pathlib import Path
from typing import BinaryIO

from app.models.ocr import BoundingBox, OCRResult, OCRTextLine
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# VietOCR will be imported lazily to handle import errors gracefully
_vietocr_predictor = None


def _get_vietocr_predictor():
    """Get or create VietOCR predictor instance."""
    global _vietocr_predictor
    if _vietocr_predictor is None:
        try:
            from vietocr.tool.predictor import Predictor
            from vietocr.tool.config import Cfg

            # Configure VietOCR
            config = Cfg.load_config_from_name('vgg_transformer')
            # Use CPU by default, can be changed to GPU if available
            config['device'] = 'cpu'
            config['cnn']['pretrained'] = False
            config['predictor']['beamsearch'] = False

            _vietocr_predictor = Predictor(config)
            logger.info("VietOCR initialized successfully")
        except ImportError:
            logger.error("VietOCR not installed. Please install it: pip install vietocr")
            raise
        except Exception as e:
            logger.error(f"Failed to initialize VietOCR: {e}")
            raise
    return _vietocr_predictor


class OCRServiceVietOCR:
    """OCR Service using VietOCR for Vietnamese text processing."""

    @staticmethod
    async def process_image(image_path: str | Path) -> OCRResult:
        """
        Process image file and extract text using VietOCR.

        Args:
            image_path: Path to image file

        Returns:
            OCRResult with extracted text and metadata
        """
        import time
        from PIL import Image

        start_time = time.time()

        try:
            predictor = _get_vietocr_predictor()
            image_path_str = str(image_path)

            # Load image
            img = Image.open(image_path_str)

            # Process image with VietOCR
            # VietOCR processes the whole image at once
            text = predictor.predict(img)

            # Create a single text line result
            # Note: VietOCR doesn't provide bounding boxes by default
            # We'll create a single line result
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
                metadata={"image_path": image_path_str, "engine": "vietocr"},
            )

        except Exception as e:
            logger.error(f"VietOCR processing failed: {e}")
            raise

    @staticmethod
    async def process_image_bytes(image_bytes: bytes) -> OCRResult:
        """
        Process image bytes and extract text.

        Args:
            image_bytes: Image file bytes

        Returns:
            OCRResult with extracted text
        """
        import tempfile
        from pathlib import Path
        from PIL import Image
        import io

        # Load image from bytes
        img = Image.open(io.BytesIO(image_bytes))

        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp_file:
            img.save(tmp_file.name, "JPEG")
            tmp_path = Path(tmp_file.name)

        try:
            result = await OCRServiceVietOCR.process_image(tmp_path)
            return result
        finally:
            # Clean up temporary file
            if tmp_path.exists():
                tmp_path.unlink()

