"""Run OCR benchmark script - VietOCR Hybrid only."""

import asyncio
import json
import logging
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.services.benchmark_service import BenchmarkService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def main():
    """Run benchmark and save report."""
    # Find test images
    resources_dir = Path("resources/img")
    if not resources_dir.exists():
        logger.error(f"Resources directory not found: {resources_dir}")
        return

    image_paths = [str(p) for p in resources_dir.glob("*.png")]
    if not image_paths:
        image_paths = [str(p) for p in resources_dir.glob("*.jpg")]

    if not image_paths:
        logger.error("No test images found")
        return

    logger.info(f"Found {len(image_paths)} test images")
    logger.info("Running benchmark for VietOCR Hybrid...")

    # Run benchmark
    report = await BenchmarkService.run_benchmark(image_paths, iterations=3)

    # Print results
    print("\n" + "=" * 70)
    print("📊 BENCHMARK REPORT")
    print("=" * 70)
    print(f"\n📁 Total images tested: {report['total_images']}")
    print(f"🔧 Engine: VietOCR Hybrid")

    print("\n🔬 Single Image Performance:")
    print("-" * 70)
    for result in report.get("results", []):
        if "error" not in result:
            print(f"\n✅ VIETOCR_HYBRID")
            print(f"   Device: {result['device']}")
            print(f"   Avg time: {result['avg_time']:.2f}s")
            print(f"   Min time: {result['min_time']:.2f}s")
            print(f"   Max time: {result['max_time']:.2f}s")
            print(f"   Text length: {result['text_length']} chars")
            if result["text_length"] > 50:
                print(f"   Sample: {result['sample_text'][:150]}...")

    print("\n🔬 Batch Processing Performance:")
    print("-" * 70)
    for result in report.get("batch_results", []):
        if "error" not in result:
            print(f"\n✅ VIETOCR_HYBRID")
            print(f"   Device: {result['device']}")
            print(f"   Processed: {result['successful']}/{result['total_images']}")
            print(f"   Total time: {result['total_time']:.2f}s")
            print(f"   Avg per image: {result['avg_time_per_image']:.2f}s")
            print(f"   Throughput: {result['throughput']:.2f} images/s")

    print("\n📋 Summary:")
    print("-" * 70)
    summary = report.get("summary", {})
    if summary:
        print(f"   Fastest: {summary.get('fastest_engine')} ({summary.get('fastest_avg_time', 0):.2f}s)")
        print(f"   Most text: {summary.get('most_text_engine')} ({summary.get('most_text_length', 0)} chars)")

    print("\n💡 Recommendations:")
    print("-" * 70)
    for rec in report.get("recommendations", []):
        print(f"   {rec}")

    # Save report
    reports_dir = Path("docs/benchmark_reports")
    reports_dir.mkdir(parents=True, exist_ok=True)
    report_file = reports_dir / f"benchmark_{report['timestamp']}.json"
    
    with open(report_file, "w") as f:
        json.dump(report, f, indent=2)
    
    print(f"\n💾 Report saved to: {report_file}")
    print("\n" + "=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
