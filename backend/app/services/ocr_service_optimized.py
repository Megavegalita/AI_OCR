"""Optimized OCR Service với batch processing để tận dụng GPU tối đa."""

import logging
import asyncio
from pathlib import Path
from typing import List

from app.models.ocr import OCRResult
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class OptimizedOCRService:
    """OCR Service với batch processing và GPU optimization."""

    @staticmethod
    async def process_batch(
        image_paths: List[str | Path],
        engine: str = "auto",
        batch_size: int = 4,
    ) -> List[OCRResult]:
        """
        Process multiple images in batch để tận dụng GPU tối đa.

        Args:
            image_paths: List of image paths
            engine: "vietocr", "paddleocr", or "auto"
            batch_size: Number of images to process concurrently

        Returns:
            List of OCRResult
        """
        # Detect GPU để quyết định batch size
        try:
            from app.services.vietocr_service_simple import _detect_gpu_device
            device = _detect_gpu_device()
            
            # Optimize batch size based on device
            if device == 'cuda':
                optimal_batch = min(batch_size, 16)  # NVIDIA GPU can handle more
            elif device == 'mps':
                optimal_batch = min(batch_size, 8)   # Apple Silicon optimal
            else:
                optimal_batch = min(batch_size, 4)    # CPU conservative
                
            logger.info(f"Processing batch with device={device}, batch_size={optimal_batch}")
        except:
            optimal_batch = batch_size

        # Choose engine
        if engine == "auto":
            # Prefer VietOCR for Vietnamese if available
            if settings.ocr_lang == 'vi':
                try:
                    from app.services.vietocr_service_simple import VietOCRServiceSimple
                    engine = "vietocr"
                except:
                    engine = "paddleocr"
            else:
                engine = "paddleocr"

        # Process in batches
        results = []
        for i in range(0, len(image_paths), optimal_batch):
            batch = image_paths[i:i + optimal_batch]
            
            if engine == "vietocr":
                tasks = [VietOCRServiceSimple.process_image(img) for img in batch]
            else:
                from app.services.ocr_service import OCRService
                tasks = [OCRService.process_image(img) for img in batch]
            
            batch_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in batch_results:
                if isinstance(result, Exception):
                    logger.error(f"Batch processing error: {result}")
                    # Create error result
                    results.append(OCRResult(
                        text="",
                        lines=[],
                        confidence=0.0,
                        processing_time_ms=0,
                        metadata={"error": str(result)},
                    ))
                else:
                    results.append(result)
        
        return results

    @staticmethod
    async def process_single_optimized(image_path: str | Path) -> OCRResult:
        """
        Process single image với engine được chọn tự động dựa trên GPU availability.

        Args:
            image_path: Path to image

        Returns:
            OCRResult
        """
        # Detect GPU và chọn engine tối ưu
        try:
            from app.services.vietocr_service_simple import _detect_gpu_device
            device = _detect_gpu_device()
            
            # Prefer VietOCR nếu có GPU và tiếng Việt
            if device != 'cpu' and settings.ocr_lang == 'vi':
                try:
                    from app.services.vietocr_service_simple import VietOCRServiceSimple
                    logger.info(f"Using VietOCR with {device} for optimized processing")
                    return await VietOCRServiceSimple.process_image(image_path)
                except Exception as e:
                    logger.warning(f"VietOCR failed, falling back: {e}")
        except:
            pass
        
        # Fallback to standard OCR service
        from app.services.ocr_service import OCRService
        return await OCRService.process_image(image_path)

