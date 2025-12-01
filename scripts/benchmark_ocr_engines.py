#!/usr/bin/env python3
"""Benchmark và so sánh VietOCR vs PaddleOCR với GPU optimization."""

import sys
import os
import asyncio
import time
from pathlib import Path
from typing import Dict, List
import statistics

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.services.vietocr_service_simple import VietOCRServiceSimple, _detect_gpu_device
from app.services.ocr_service import OCRService
from app.models.ocr import OCRResult


async def benchmark_vietocr(image_path: str, iterations: int = 3) -> Dict:
    """Benchmark VietOCR."""
    print(f"\n{'='*70}")
    print(f"🔬 Benchmarking VietOCR")
    print('='*70)
    
    device = _detect_gpu_device()
    print(f"🔧 Device: {device}")
    
    times = []
    results = []
    
    for i in range(iterations):
        start = time.time()
        try:
            result = await VietOCRServiceSimple.process_image(image_path)
            elapsed = time.time() - start
            times.append(elapsed)
            results.append(result)
            print(f"  Iteration {i+1}: {elapsed:.2f}s | Text length: {len(result.text)}")
        except Exception as e:
            print(f"  ❌ Iteration {i+1} failed: {e}")
    
    if not times:
        return {"error": "All iterations failed"}
    
    return {
        "engine": "VietOCR",
        "device": device,
        "times": times,
        "avg_time": statistics.mean(times),
        "min_time": min(times),
        "max_time": max(times),
        "std_dev": statistics.stdev(times) if len(times) > 1 else 0,
        "text_length": len(results[0].text) if results else 0,
        "sample_text": results[0].text[:200] if results else "",
    }


async def benchmark_paddleocr(image_path: str, iterations: int = 3) -> Dict:
    """Benchmark PaddleOCR."""
    print(f"\n{'='*70}")
    print(f"🔬 Benchmarking PaddleOCR")
    print('='*70)
    
    times = []
    results = []
    
    for i in range(iterations):
        start = time.time()
        try:
            result = await OCRService.process_image(image_path)
            # Check if it's actually PaddleOCR (not VietOCR fallback)
            engine = result.metadata.get('engine', 'unknown')
            if engine != 'paddleocr':
                print(f"  ⚠️  Iteration {i+1}: Using {engine} instead of PaddleOCR")
            
            elapsed = time.time() - start
            times.append(elapsed)
            results.append(result)
            print(f"  Iteration {i+1}: {elapsed:.2f}s | Text length: {len(result.text)}")
        except Exception as e:
            print(f"  ❌ Iteration {i+1} failed: {e}")
    
    if not times:
        return {"error": "All iterations failed"}
    
    return {
        "engine": "PaddleOCR",
        "device": "CPU/GPU (auto)",
        "times": times,
        "avg_time": statistics.mean(times),
        "min_time": min(times),
        "max_time": max(times),
        "std_dev": statistics.stdev(times) if len(times) > 1 else 0,
        "text_length": len(results[0].text) if results else 0,
        "sample_text": results[0].text[:200] if results else "",
    }


async def benchmark_batch_processing(image_paths: List[str], engine: str = "vietocr") -> Dict:
    """Benchmark batch processing để tận dụng GPU tối đa."""
    print(f"\n{'='*70}")
    print(f"🔬 Benchmarking Batch Processing ({engine.upper()})")
    print('='*70)
    
    device = _detect_gpu_device()
    print(f"🔧 Device: {device}")
    print(f"📁 Processing {len(image_paths)} images in batch...")
    
    start = time.time()
    results = []
    
    if engine == "vietocr":
        # Process all images concurrently
        tasks = [VietOCRServiceSimple.process_image(img) for img in image_paths]
        results = await asyncio.gather(*tasks, return_exceptions=True)
    else:
        # PaddleOCR
        tasks = [OCRService.process_image(img) for img in image_paths]
        results = await asyncio.gather(*tasks, return_exceptions=True)
    
    total_time = time.time() - start
    avg_time_per_image = total_time / len(image_paths)
    
    successful = [r for r in results if not isinstance(r, Exception)]
    failed = [r for r in results if isinstance(r, Exception)]
    
    return {
        "engine": engine,
        "device": device,
        "total_images": len(image_paths),
        "successful": len(successful),
        "failed": len(failed),
        "total_time": total_time,
        "avg_time_per_image": avg_time_per_image,
        "throughput": len(successful) / total_time if total_time > 0 else 0,
    }


async def main():
    """Main benchmark function."""
    print("="*70)
    print("🚀 OCR ENGINE BENCHMARK - GPU Optimization")
    print("="*70)
    print()
    
    # Detect GPU
    device = _detect_gpu_device()
    print(f"🔧 Detected device: {device}")
    if device == 'mps':
        print("✅ Apple Silicon GPU (MPS) + Neural Engine")
    elif device == 'cuda':
        print("✅ NVIDIA GPU (CUDA)")
    else:
        print("⚠️  CPU only")
    print()
    
    # Get test images
    img_dir = Path("resources/img")
    images = sorted(img_dir.glob("*.png"))
    
    if not images:
        print(f"❌ No images found in {img_dir}")
        return
    
    print(f"📁 Found {len(images)} test images")
    
    # Test với ảnh đầu tiên
    test_image = str(images[0])
    print(f"\n📸 Test image: {Path(test_image).name}")
    
    # Benchmark VietOCR
    vietocr_result = await benchmark_vietocr(test_image, iterations=3)
    
    # Benchmark PaddleOCR
    paddleocr_result = await benchmark_paddleocr(test_image, iterations=3)
    
    # Benchmark batch processing
    batch_images = [str(img) for img in images[:4]]  # Test với 4 ảnh
    
    vietocr_batch = await benchmark_batch_processing(batch_images, "vietocr")
    paddleocr_batch = await benchmark_batch_processing(batch_images, "paddleocr")
    
    # Summary
    print("\n" + "="*70)
    print("📊 BENCHMARK SUMMARY")
    print("="*70)
    
    print("\n🔬 Single Image Performance:")
    print("-" * 70)
    if "error" not in vietocr_result:
        print(f"\nVietOCR ({vietocr_result['device']}):")
        print(f"  ⏱️  Avg time: {vietocr_result['avg_time']:.2f}s")
        print(f"  ⏱️  Min time: {vietocr_result['min_time']:.2f}s")
        print(f"  ⏱️  Max time: {vietocr_result['max_time']:.2f}s")
        print(f"  📏 Text length: {vietocr_result['text_length']}")
        print(f"  📝 Sample: {vietocr_result['sample_text'][:100]}...")
    
    if "error" not in paddleocr_result:
        print(f"\nPaddleOCR ({paddleocr_result['device']}):")
        print(f"  ⏱️  Avg time: {paddleocr_result['avg_time']:.2f}s")
        print(f"  ⏱️  Min time: {paddleocr_result['min_time']:.2f}s")
        print(f"  ⏱️  Max time: {paddleocr_result['max_time']:.2f}s")
        print(f"  📏 Text length: {paddleocr_result['text_length']}")
        print(f"  📝 Sample: {paddleocr_result['sample_text'][:100]}...")
    
    # Compare
    if "error" not in vietocr_result and "error" not in paddleocr_result:
        speedup = paddleocr_result['avg_time'] / vietocr_result['avg_time']
        print(f"\n⚡ Speed Comparison:")
        print(f"  VietOCR is {speedup:.2f}x {'faster' if speedup > 1 else 'slower'} than PaddleOCR")
    
    print("\n🔬 Batch Processing Performance:")
    print("-" * 70)
    print(f"\nVietOCR Batch ({vietocr_batch['device']}):")
    print(f"  📊 Processed: {vietocr_batch['successful']}/{vietocr_batch['total_images']}")
    print(f"  ⏱️  Total time: {vietocr_batch['total_time']:.2f}s")
    print(f"  ⏱️  Avg per image: {vietocr_batch['avg_time_per_image']:.2f}s")
    print(f"  🚀 Throughput: {vietocr_batch['throughput']:.2f} images/s")
    
    print(f"\nPaddleOCR Batch ({paddleocr_batch['device']}):")
    print(f"  📊 Processed: {paddleocr_batch['successful']}/{paddleocr_batch['total_images']}")
    print(f"  ⏱️  Total time: {paddleocr_batch['total_time']:.2f}s")
    print(f"  ⏱️  Avg per image: {paddleocr_batch['avg_time_per_image']:.2f}s")
    print(f"  🚀 Throughput: {paddleocr_batch['throughput']:.2f} images/s")
    
    # GPU utilization recommendations
    print("\n💡 GPU Optimization Recommendations:")
    print("-" * 70)
    if device == 'mps':
        print("  ✅ Apple Silicon (MPS):")
        print("     - Optimal concurrency: 6-8 workers")
        print("     - Batch size: 4-8 images")
        print("     - Neural Engine được sử dụng tự động")
    elif device == 'cuda':
        print("  ✅ NVIDIA GPU (CUDA):")
        print("     - Optimal concurrency: 8-16 workers")
        print("     - Batch size: 8-16 images")
        print("     - Monitor GPU memory usage")
    else:
        print("  ⚠️  CPU only:")
        print("     - Optimal concurrency: 2-4 workers")
        print("     - Batch size: 2-4 images")
        print("     - Consider using GPU for better performance")
    
    print()


if __name__ == "__main__":
    asyncio.run(main())

