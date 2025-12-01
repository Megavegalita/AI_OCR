#!/usr/bin/env python3
"""Script để chạy benchmark và tạo báo cáo."""

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.services.benchmark_service import BenchmarkService


async def main():
    """Run benchmark and generate report."""
    print("=" * 70)
    print("🚀 OCR ENGINE BENCHMARK")
    print("=" * 70)
    print()

    # Get test images
    img_dir = Path("resources/img")
    images = sorted(img_dir.glob("*.png"))
    
    if not images:
        print(f"❌ No images found in {img_dir}")
        return

    image_paths = [str(img) for img in images[:4]]  # Test với 4 ảnh đầu tiên
    print(f"📁 Found {len(image_paths)} test images")
    print()

    # Run benchmark
    print("⏳ Running benchmark...")
    print("   This may take a few minutes...")
    print()

    report = await BenchmarkService.run_benchmark(
        image_paths=image_paths,
        iterations=3,
        engines=["vietocr_simple", "vietocr_hybrid", "paddleocr"],
    )

    # Display results
    print("\n" + "=" * 70)
    print("📊 BENCHMARK REPORT")
    print("=" * 70)

    print(f"\n📁 Total images tested: {report['total_images']}")
    print(f"🔧 Engines tested: {len(report['results'])}")

    print("\n🔬 Single Image Performance:")
    print("-" * 70)
    for result in report['results']:
        if 'error' not in result:
            print(f"\n✅ {result['engine'].upper()}")
            print(f"   Device: {result['device']}")
            print(f"   Avg time: {result['avg_time']:.2f}s")
            print(f"   Min time: {result['min_time']:.2f}s")
            print(f"   Max time: {result['max_time']:.2f}s")
            print(f"   Std dev: {result['std_dev']:.2f}s")
            print(f"   Text length: {result['text_length']} chars")
            print(f"   Sample: {result['sample_text'][:80]}...")

    print("\n🔬 Batch Processing Performance:")
    print("-" * 70)
    for result in report['batch_results']:
        print(f"\n✅ {result['engine'].upper()}")
        print(f"   Device: {result['device']}")
        print(f"   Processed: {result['successful']}/{result['total_images']}")
        print(f"   Total time: {result['total_time']:.2f}s")
        print(f"   Avg per image: {result['avg_time_per_image']:.2f}s")
        print(f"   Throughput: {result['throughput']:.2f} images/s")

    print("\n📋 Summary:")
    print("-" * 70)
    summary = report['summary']
    print(f"   Fastest engine: {summary.get('fastest_engine')} ({summary.get('fastest_avg_time', 0):.2f}s)")
    print(f"   Most text extracted: {summary.get('most_text_engine')} ({summary.get('most_text_length', 0)} chars)")
    if summary.get('best_throughput_engine'):
        print(f"   Best throughput: {summary.get('best_throughput_engine')} ({summary.get('best_throughput', 0):.2f} images/s)")

    print("\n💡 Recommendations:")
    print("-" * 70)
    for rec in report['recommendations']:
        print(f"   {rec}")

    # Save report to file
    report_file = Path("docs/benchmark_reports") / f"benchmark_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    report_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(report_file, "w") as f:
        json.dump(report, f, indent=2, default=str)
    
    print(f"\n💾 Report saved to: {report_file}")
    print("\n" + "=" * 70)


if __name__ == "__main__":
    asyncio.run(main())

