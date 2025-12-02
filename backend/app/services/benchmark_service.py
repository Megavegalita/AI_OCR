"""OCR Benchmark Service."""

import asyncio
import logging
import statistics
import time
from pathlib import Path
from typing import Dict, List, Optional

from app.models.ocr import OCRResult
from app.services.vietocr_service_simple import VietOCRServiceSimple, _detect_gpu_device
from app.services.vietocr_service import VietOCRService
from app.services.ocr_service import OCRService

logger = logging.getLogger(__name__)


class BenchmarkService:
    """Service for running OCR benchmarks."""

    _last_report: Optional[Dict] = None

    @staticmethod
    async def benchmark_vietocr_simple(
        image_path: str,
        iterations: int = 3,
    ) -> Dict:
        """Benchmark VietOCR Simple (full image)."""
        device = _detect_gpu_device()
        times = []
        results = []

        for i in range(iterations):
            start = time.time()
            try:
                result = await VietOCRServiceSimple.process_image(image_path)
                elapsed = time.time() - start
                times.append(elapsed)
                results.append(result)
                logger.info(f"VietOCR Simple iteration {i+1}: {elapsed:.2f}s")
            except Exception as e:
                logger.error(f"VietOCR Simple iteration {i+1} failed: {e}")

        if not times:
            return {"error": "All iterations failed"}

        return {
            "engine": "vietocr_simple",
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
                logger.info(f"VietOCR Hybrid iteration {i+1}: {elapsed:.2f}s")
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
    async def benchmark_paddleocr(
        image_path: str,
        iterations: int = 3,
    ) -> Dict:
        """Benchmark PaddleOCR - Pure PaddleOCR (no VietOCR fallback)."""
        from app.services.paddleocr_service import PaddleOCRService
        
        times = []
        results = []

        for i in range(iterations):
            start = time.time()
            try:
                # Use pure PaddleOCR service (no VietOCR fallback)
                result = await PaddleOCRService.process_image(image_path)
                elapsed = time.time() - start
                times.append(elapsed)
                results.append(result)
                
                logger.info(f"PaddleOCR iteration {i+1}: {elapsed:.2f}s | Text length: {len(result.text)}")
            except Exception as e:
                logger.error(f"PaddleOCR iteration {i+1} failed: {e}")

        if not times:
            return {"error": "All iterations failed"}

        return {
            "engine": "paddleocr",
            "device": "CPU/GPU (auto)",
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
        engine: str,
    ) -> Dict:
        """Benchmark batch processing."""
        device = _detect_gpu_device()
        start = time.time()
        results = []

        try:
            if engine == "vietocr_simple":
                tasks = [
                    VietOCRServiceSimple.process_image(img) for img in image_paths
                ]
            elif engine == "vietocr_hybrid":
                tasks = [VietOCRService.process_image(img) for img in image_paths]
            else:  # paddleocr
                from app.services.paddleocr_service import PaddleOCRService
                tasks = [PaddleOCRService.process_image(img) for img in image_paths]

            results = await asyncio.gather(*tasks, return_exceptions=True)
        except Exception as e:
            logger.error(f"Batch processing failed: {e}")

        total_time = time.time() - start
        successful = [r for r in results if not isinstance(r, Exception)]
        failed = [r for r in results if isinstance(r, Exception)]

        return {
            "engine": engine,
            "device": device,
            "total_images": len(image_paths),
            "successful": len(successful),
            "failed": len(failed),
            "total_time": total_time,
            "avg_time_per_image": total_time / len(image_paths) if image_paths else 0,
            "throughput": len(successful) / total_time if total_time > 0 else 0,
        }

    @staticmethod
    async def run_benchmark(
        image_paths: List[str],
        iterations: int = 3,
        engines: Optional[List[str]] = None,
    ) -> Dict:
        """
        Run comprehensive benchmark.

        Args:
            image_paths: List of image paths to test
            iterations: Number of iterations per engine
            engines: List of engines to test (default: all)

        Returns:
            Benchmark report
        """
        if engines is None:
            engines = ["vietocr_simple", "vietocr_hybrid", "paddleocr"]

        logger.info(f"Starting benchmark with {len(image_paths)} images")
        logger.info(f"Engines: {engines}, Iterations: {iterations}")

        # Test single image (first image)
        test_image = image_paths[0] if image_paths else None
        if not test_image:
            raise ValueError("No images provided")

        results = []
        batch_results = []

        # Benchmark each engine
        for engine in engines:
            try:
                if engine == "vietocr_simple":
                    result = await BenchmarkService.benchmark_vietocr_simple(
                        test_image, iterations
                    )
                elif engine == "vietocr_hybrid":
                    result = await BenchmarkService.benchmark_vietocr_hybrid(
                        test_image, iterations
                    )
                elif engine == "paddleocr":
                    result = await BenchmarkService.benchmark_paddleocr(
                        test_image, iterations
                    )
                else:
                    logger.warning(f"Unknown engine: {engine}")
                    continue

                if "error" not in result:
                    results.append(result)

                # Batch benchmark
                batch_result = await BenchmarkService.benchmark_batch(
                    image_paths[:4], engine  # Test with first 4 images
                )
                batch_results.append(batch_result)

            except Exception as e:
                logger.error(f"Benchmark failed for {engine}: {e}")

        # Generate summary
        summary = BenchmarkService._generate_summary(results, batch_results)
        recommendations = BenchmarkService._generate_recommendations(
            results, batch_results
        )

        report = {
            "total_images": len(image_paths),
            "results": results,
            "batch_results": batch_results,
            "summary": summary,
            "recommendations": recommendations,
        }

        # Store last report
        BenchmarkService._last_report = report

        return report

    @staticmethod
    def _generate_summary(results: List[Dict], batch_results: List[Dict]) -> Dict:
        """Generate benchmark summary."""
        if not results:
            return {"error": "No results available"}

        # Find fastest and most accurate
        fastest = min(results, key=lambda x: x.get("avg_time", float("inf")))
        longest_text = max(results, key=lambda x: x.get("text_length", 0))

        # Batch performance
        best_throughput = max(
            batch_results, key=lambda x: x.get("throughput", 0)
        ) if batch_results else None

        return {
            "fastest_engine": fastest.get("engine"),
            "fastest_avg_time": fastest.get("avg_time"),
            "most_text_engine": longest_text.get("engine"),
            "most_text_length": longest_text.get("text_length"),
            "best_throughput_engine": best_throughput.get("engine") if best_throughput else None,
            "best_throughput": best_throughput.get("throughput") if best_throughput else 0,
        }

    @staticmethod
    def _generate_recommendations(
        results: List[Dict], batch_results: List[Dict]
    ) -> List[str]:
        """Generate recommendations based on benchmark results."""
        recommendations = []

        if not results:
            return ["No benchmark results available"]

        device = _detect_gpu_device()

        # GPU recommendations
        if device == "mps":
            recommendations.append(
                "✅ Apple Silicon GPU (MPS) + Neural Engine detected"
            )
            recommendations.append("💡 Optimal concurrency: 6-8 workers")
            recommendations.append("💡 Optimal batch size: 4-8 images")
        elif device == "cuda":
            recommendations.append("✅ NVIDIA GPU (CUDA) detected")
            recommendations.append("💡 Optimal concurrency: 8-16 workers")
            recommendations.append("💡 Optimal batch size: 8-16 images")
        else:
            recommendations.append("⚠️ CPU only - consider using GPU for better performance")

        # Engine recommendations
        fastest = min(results, key=lambda x: x.get("avg_time", float("inf")))
        longest_text = max(results, key=lambda x: x.get("text_length", 0))

        if fastest.get("engine") == "vietocr_hybrid":
            recommendations.append(
                "✅ VietOCR Hybrid (PaddleOCR detection + VietOCR recognition) "
                "provides best accuracy for Vietnamese text"
            )
        elif longest_text.get("text_length") > 100:
            recommendations.append(
                f"✅ {longest_text.get('engine')} extracts most text "
                f"({longest_text.get('text_length')} characters)"
            )

        # Performance recommendations
        if batch_results:
            best_throughput = max(
                batch_results, key=lambda x: x.get("throughput", 0)
            )
            recommendations.append(
                f"🚀 {best_throughput.get('engine')} has best throughput: "
                f"{best_throughput.get('throughput', 0):.2f} images/s"
            )

        return recommendations

    @staticmethod
    async def get_last_report() -> Optional[Dict]:
        """Get last benchmark report."""
        return BenchmarkService._last_report

