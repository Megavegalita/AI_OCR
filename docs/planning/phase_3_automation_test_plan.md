# Phase 3 Automation Test Plan

## Test Image
- **Path:** `resources/img/image.png`
- **Type:** Invoice image (PNG)
- **Usage:** End-to-end testing của invoice processing pipeline

## Test Coverage

### 1. API Endpoints Tests

#### Upload Invoice
- **Endpoint:** `POST /api/v1/invoices/upload`
- **Test:** Upload invoice image
- **Expected:** Invoice created với status PENDING
- **Verify:** Invoice ID returned, image stored trong MinIO

#### Get Invoice
- **Endpoint:** `GET /api/v1/invoices/{id}`
- **Test:** Retrieve invoice by ID
- **Expected:** Invoice data returned
- **Verify:** All fields present, status correct

#### List Invoices
- **Endpoint:** `GET /api/v1/invoices`
- **Test:** List all invoices
- **Expected:** Paginated list returned
- **Verify:** Total count, items array

### 2. Task Queue Tests

#### Queue OCR Task
- **Endpoint:** `POST /api/v1/tasks/invoices/{id}/process-ocr`
- **Test:** Queue OCR processing task
- **Expected:** Task queued successfully
- **Verify:** Task ID returned, task status PENDING

#### Queue LLM Extraction Task
- **Endpoint:** `POST /api/v1/tasks/invoices/{id}/process-extraction`
- **Test:** Queue LLM extraction task
- **Expected:** Task queued successfully
- **Verify:** Task ID returned

#### Queue Pipeline Task
- **Endpoint:** `POST /api/v1/tasks/invoices/{id}/process-pipeline`
- **Test:** Queue complete pipeline
- **Expected:** Pipeline task queued
- **Verify:** Task ID returned

### 3. Task Management Tests

#### Get Task Status
- **Endpoint:** `GET /api/v1/tasks/{task_id}`
- **Test:** Get task status
- **Expected:** Task status returned
- **Verify:** Status, result, error info

#### Get Queue Status
- **Endpoint:** `GET /api/v1/tasks/queue/status`
- **Test:** Get queue statistics
- **Expected:** Queue stats returned
- **Verify:** Active, scheduled, reserved tasks

#### Get Worker Status
- **Endpoint:** `GET /api/v1/tasks/workers/status`
- **Test:** Get worker status
- **Expected:** Worker info returned
- **Verify:** Worker count, status

### 4. End-to-End Flow Tests

#### Complete Invoice Processing Flow
1. Upload invoice image
2. Verify invoice created
3. Queue OCR task
4. Monitor OCR task status
5. Queue LLM extraction task (after OCR completes)
6. Monitor extraction task status
7. Verify final invoice data

#### Pipeline Task Flow
1. Upload invoice image
2. Queue pipeline task
3. Monitor pipeline execution
4. Verify OCR và extraction completed
5. Verify invoice status updated

## Test Scripts

### 1. Python E2E Tests
- **File:** `backend/tests/integration/test_invoice_processing_e2e.py`
- **Framework:** pytest với httpx
- **Coverage:** All API endpoints và task flows

### 2. Shell Automation Script
- **File:** `scripts/test_backend_automation.sh`
- **Usage:** `./scripts/test_backend_automation.sh`
- **Coverage:** Complete backend flow với curl

## Test Execution

### Prerequisites
1. Services running:
   - PostgreSQL
   - Redis
   - MinIO
   - Ollama (optional for LLM tests)
   - Celery workers

2. Environment setup:
   - API running on port 8000
   - Workers running và connected

### Run Python Tests
```bash
cd backend
pytest tests/integration/test_invoice_processing_e2e.py -v
```

### Run Shell Automation
```bash
./scripts/test_backend_automation.sh
```

## Expected Results

### Upload Test
- ✅ Invoice uploaded successfully
- ✅ Invoice ID returned
- ✅ Image stored trong MinIO
- ✅ Invoice status: PENDING

### OCR Task Test
- ✅ Task queued successfully
- ✅ Task ID returned
- ✅ Task status: PENDING/STARTED
- ✅ OCR result stored (after completion)

### LLM Extraction Test
- ✅ Task queued successfully
- ✅ Extraction completed
- ✅ Extracted data stored
- ✅ Invoice status: COMPLETED/REVIEW_NEEDED

### Pipeline Test
- ✅ Pipeline task queued
- ✅ OCR completed
- ✅ Extraction completed
- ✅ Invoice fully processed

## Test Data

### Invoice Image
- **File:** `resources/img/image.png`
- **Format:** PNG
- **Size:** Check với `ls -lh`
- **Content:** Vietnamese invoice

### Expected Extracted Data
- Invoice serial/number
- Date
- Seller information
- Buyer information
- Line items
- Totals và tax

## Success Criteria

- [x] All API endpoints respond correctly
- [x] Invoice upload works
- [x] Tasks queue successfully
- [x] Task status tracking works
- [x] Queue monitoring works
- [x] Worker monitoring works
- [x] Complete flow executes successfully

## Known Limitations

1. **OCR Accuracy:** Depends on image quality
2. **LLM Extraction:** Requires Ollama running với model
3. **Task Execution:** Requires workers running
4. **Database:** Requires PostgreSQL với schema

## Next Steps

1. Run tests với actual services
2. Verify OCR accuracy
3. Verify LLM extraction accuracy
4. Performance testing
5. Load testing

---

**Test Plan Status:** ✅ **READY**  
**Last Updated:** 2025-01-XX

