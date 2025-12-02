#!/usr/bin/env python3
"""Direct test script for invoice processing với image."""

import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.db.repository import InvoiceRepository
from app.models.invoice import InvoiceCreate
from app.services.minio_service import MinIOService
from app.worker.tasks import process_ocr_task


async def test_invoice_processing():
    """Test invoice processing với image."""
    print("=== Test Invoice Processing ===")
    print("")
    
    # Test image path
    image_path = Path(__file__).parent.parent / "resources" / "img" / "image.png"
    
    if not image_path.exists():
        print(f"❌ Image not found: {image_path}")
        return
    
    print(f"✅ Image found: {image_path}")
    print(f"   Size: {image_path.stat().st_size / 1024:.1f} KB")
    print("")
    
    try:
        # Step 1: Upload to MinIO
        print("1. Uploading image to MinIO...")
        with open(image_path, "rb") as f:
            image_bytes = f.read()
        
        object_name = f"invoices/test/{image_path.name}"
        await MinIOService.upload_file_bytes(image_bytes, object_name, "image/png")
        image_url = await MinIOService.get_file_url(object_name)
        print(f"   ✅ Uploaded: {object_name}")
        print(f"   URL: {image_url}")
        print("")
        
        # Step 2: Create invoice record
        print("2. Creating invoice record...")
        invoice_data = InvoiceCreate(
            status="PENDING",
            image_url=image_url,
            image_path=object_name,
        )
        invoice = await InvoiceRepository.create(invoice_data)
        print(f"   ✅ Invoice created: {invoice.id}")
        print(f"   Status: {invoice.status}")
        print("")
        
        # Step 3: Queue OCR task
        print("3. Queueing OCR task...")
        task = process_ocr_task.delay(str(invoice.id))
        print(f"   ✅ Task queued: {task.id}")
        print(f"   Task status: {task.state}")
        print("")
        
        # Step 4: Check task status
        print("4. Checking task status...")
        await asyncio.sleep(2)
        task_result = task.get(timeout=1)
        print(f"   Task ready: {task.ready()}")
        print(f"   Task successful: {task.successful() if task.ready() else 'N/A'}")
        print("")
        
        # Step 5: Get updated invoice
        print("5. Getting updated invoice...")
        updated_invoice = await InvoiceRepository.get_by_id(invoice.id)
        print(f"   Status: {updated_invoice.status}")
        print(f"   OCR text length: {len(updated_invoice.ocr_text) if updated_invoice.ocr_text else 0}")
        print("")
        
        print("✅ Test completed successfully!")
        print(f"   Invoice ID: {invoice.id}")
        print(f"   Task ID: {task.id}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_invoice_processing())

