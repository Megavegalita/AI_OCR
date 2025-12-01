#!/usr/bin/env python3
"""Process invoices với GPU trên macOS M4 Pro."""

import sys
import os
import asyncio
import time
from pathlib import Path

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.services.vietocr_service import VietOCRService, _detect_gpu_device
from app.services.minio_service import MinIOService
from app.db.repository import InvoiceRepository
from app.models.invoice import InvoiceCreate
from app.worker.tasks import process_ocr_task

async def process_invoice_with_gpu(image_path: str):
    """Process invoice với GPU."""
    print(f"\n{'='*70}")
    print(f"📸 Processing: {os.path.basename(image_path)}")
    print('='*70)
    
    # Detect GPU
    device = _detect_gpu_device()
    print(f"🔧 Device: {device}")
    
    if device == 'mps':
        print("✅ Using Apple Silicon GPU (MPS)")
    elif device == 'cuda':
        print("✅ Using NVIDIA GPU (CUDA)")
    else:
        print("⚠️  Using CPU")
    
    # Process image
    start_time = time.time()
    try:
        result = await VietOCRService.process_image(image_path)
        processing_time = time.time() - start_time
        
        print(f"\n✅ OCR Success!")
        print(f"⏱️  Processing time: {processing_time:.2f}s")
        print(f"📏 Text length: {len(result.text)}")
        print(f"📊 Confidence: {result.confidence:.2f}")
        print(f"🔧 Engine: {result.metadata.get('engine', 'unknown')}")
        
        print(f"\n📝 OCR Text:")
        print("-" * 70)
        lines = result.text.split('\n')
        for i, line in enumerate(lines[:30], 1):
            if line.strip():
                print(f"{i:2d}. {line}")
        if len(lines) > 30:
            print(f"... ({len(lines) - 30} more lines)")
        print("-" * 70)
        
        return result
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None

async def main():
    """Main function."""
    print("="*70)
    print("🚀 GPU OCR PROCESSING - macOS M4 Pro")
    print("="*70)
    print()
    
    # Test GPU detection
    device = _detect_gpu_device()
    print(f"🔧 Detected device: {device}")
    print()
    
    if device != 'mps' and device != 'cuda':
        print("⚠️  Warning: No GPU detected. Processing will be slow.")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            return
    
    # Process all images
    img_dir = Path("resources/img")
    images = sorted(img_dir.glob("*.png"))
    
    if not images:
        print(f"\n❌ No images found in {img_dir}")
        return
    
    print(f"📁 Found {len(images)} images")
    print()
    
    results = []
    total_start = time.time()
    
    for i, img_path in enumerate(images, 1):
        print(f"\n[{i}/{len(images)}]")
        result = await process_invoice_with_gpu(str(img_path))
        if result:
            results.append((img_path.name, result))
        time.sleep(0.5)  # Small delay between images
    
    total_time = time.time() - total_start
    
    # Summary
    print("\n" + "="*70)
    print("📊 SUMMARY")
    print("="*70)
    print(f"✅ Processed: {len(results)}/{len(images)} images")
    print(f"⏱️  Total time: {total_time:.2f}s")
    if results:
        print(f"⏱️  Average time per image: {total_time/len(images):.2f}s")
    print(f"🔧 Device used: {device}")
    print()
    
    # Show text samples
    if results:
        print("📝 Text Samples:")
        print("-" * 70)
        for name, result in results[:3]:
            print(f"\n{name}:")
            preview = result.text[:200].replace('\n', ' ')
            print(f"  {preview}...")
        print("-" * 70)

if __name__ == "__main__":
    asyncio.run(main())
