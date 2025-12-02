"""OCR Benchmark Service - Simplified for VietOCR Hybrid only."""

import asyncio
import logging
import statistics
import time
from pathlib import Path
from typing import Dict, List, Optional

from app.models.ocr import OCRResult
from app.services.vietocr_service import VietOCRService, _detect_gpu_device

logger = logging.getLogger(__name__)


class BenchmarkService:
    """Service for running OCR benchmarks (VietOCR Hybrid only)."""

    _last_report: Optional[Dict] = None

    @staticmethod
    async def benchmark_vietocr_hybrid(
        image_path: str,
        iterations: int = 3,
    ) -> Dict:
        """Benchmark VietOCR Hybrid (PaddleOCR detection + VietOCR recognition)."""
        device = _detect_gpu_device()
        times = []
        results = []

        for i in range(iterations):
            start = time.time()
            try:
                result = await VietOCRService.process_image(image_path)
                elapsed = time.time() - start
                times.append(elapsed)
                results.append(result)
                logger.info(f"VietOCR Hybrid iteration {i+1}: {elapsed:.2f}s | Text: {len(result.text)} chars")
            except Exception as e:
                logger.error(f"VietOCR Hybrid iteration {i+1} failed: {e}")

        if not times:
            return {"error": "All iterations failed"}

        return {
            "engine": "vietocr_hybrid",
            "device": device,
            "times": times,
            "avg_time": statistics.mean(times),
            "min_time": min(times),
            "max_time": max(times),
            "std_dev": statistics.stdev(times) if len(times) > 1 else 0,
            "text_length": len(results[0].text) if results else 0,
            "sample_text": results[0].text[:200] if results else "",
        }

    @staticmethod
    async def benchmark_batch(
        image_paths: List[str],
        iterations: int = 1,
    ) -> Dict:
        """Benchmark batch processing with VietOCR Hybrid."""
        device = _detect_gpu_device()
        start = time.time()
        results = []

        try:
            # Process all images concurrently for maximum GPU utilization
            tasks = [VietOCRService.process_image(img) for img in image_paths]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Filter out exceptions
            successful_results = [r for r in results if isinstance(r, OCRResult)]
            failed = len(results) - len(successful_results)
            
            total_time = time.time() - start
            
            return {
                "engine": "vietocr_hybrid",
                "device": device,
                "total_images": len(image_paths),
                "successful": len(successful_results),
                "failed": failed,
                "total_time": total_time,
                "avg_time_per_image": total_time / len(image_paths) if image_paths else 0,
                "throughput": len(successful_results) / total_time if total_time > 0 else 0,
            }
        except Exception as e:
            logger.error(f"Batch benchmark failed: {e}")
            return {
                "engine": "vietocr_hybrid",
                "device": device,
                "error": str(e),
            }

    @staticmethod
    async def run_benchmark(
        image_paths: List[str],
        iterations: int = 3,
    ) -> Dict:
        """
        Run complete benchmark for VietOCR Hybrid.
        
        Args:
            image_paths: List of image paths to benchmark
            iterations: Number of iterations per image
            
        Returns:
            Benchmark report dictionary
        """
        logger.info(f"Starting benchmark with {len(image_paths)} images, {iterations} iterations each")
        
        # Single image performance
        results = []
        for img_path in image_paths:
            result = await BenchmarkService.benchmark_vietocr_hybrid(img_path, iterations)
            if "error" not in result:
                results.append(result)
        
        # Batch processing performance
        batch_result = await BenchmarkService.benchmark_batch(image_paths, iterations)
        
        # Generate summary
        if results:
            fastest = min(results, key=lambda x: x["avg_time"])
            most_text = max(results, key=lambda x: x["text_length"])
            
            summary = {
                "fastest_engine": fastest["engine"],
                "fastest_avg_time": fastest["avg_time"],
                "most_text_engine": most_text["engine"],
                "most_text_length": most_text["text_length"],
            }
        else:
            summary = {}
        
        # Generate recommendations
        recommendations = []
        device = _detect_gpu_device()
        
        if device == 'mps':
            recommendations.append("✅ Apple Silicon GPU (MPS) + Neural Engine detected")
            recommendations.append("💡 Optimal concurrency: 6-8 workers")
            recommendations.append("💡 Optimal batch size: 4-8 images")
        elif device == 'cuda':
            recommendations.append("✅ NVIDIA CUDA GPU detected")
            recommendations.append("💡 Optimal concurrency: 4-6 workers")
            recommendations.append("💡 Optimal batch size: 8-16 images")
        else:
            recommendations.append("⚠️ No GPU detected, using CPU")
            recommendations.append("💡 Optimal concurrency: 2-4 workers")
            recommendations.append("💡 Optimal batch size: 2-4 images")
        
        if results:
            recommendations.append(f"✅ vietocr_hybrid extracts {most_text['text_length']} characters")
        
        report = {
            "timestamp": time.strftime("%Y%m%d_%H%M%S"),
            "total_images": len(image_paths),
            "iterations": iterations,
            "results": results,
            "batch_results": [batch_result] if "error" not in batch_result else [],
            "summary": summary,
            "recommendations": recommendations,
        }
        
        BenchmarkService._last_report = report
        return report

    @staticmethod
    def get_last_report() -> Optional[Dict]:
        """Get the last benchmark report."""
        return BenchmarkService._last_report
