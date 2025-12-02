# Phase 3 Runtime Test Report: Celery Workers

## Test Date
2025-01-XX

## Test Environment

### Services Status
- **PostgreSQL:** ✅ Running (port 5432)
- **Redis:** ✅ Running (port 6379)
- **MinIO:** ✅ Running (ports 9000, 9001)
- **Ollama:** ⚠️ Running (may need model download)
- **Worker OCR:** ⏳ Testing
- **Worker AI:** ⏳ Testing

## Runtime Tests

### Test 1: Worker Connection

**Test:** Verify workers connect to Redis broker

**Command:**
```bash
celery -A app.worker.celery_app inspect active
```

**Expected Result:**
- Workers should connect to Redis
- Should see worker stats

**Actual Result:**
- ⏳ Testing...

**Status:** ⏳ PENDING

---

### Test 2: Task Registration

**Test:** Verify tasks are registered với workers

**Command:**
```bash
celery -A app.worker.celery_app inspect registered
```

**Expected Result:**
- `app.worker.tasks.process_ocr_task` registered
- `app.worker.tasks.process_llm_extraction_task` registered
- `app.worker.tasks.process_invoice_pipeline` registered

**Actual Result:**
- ⏳ Testing...

**Status:** ⏳ PENDING

---

### Test 3: Queue Status

**Test:** Test queue status utility

**Expected Result:**
- Queue status returned
- Active/scheduled/reserved tasks counted
- Queue stats available

**Actual Result:**
- ⏳ Testing...

**Status:** ⏳ PENDING

---

### Test 4: Worker Status

**Test:** Test worker status utility

**Expected Result:**
- Worker status returned
- Online workers counted
- Worker stats available

**Actual Result:**
- ⏳ Testing...

**Status:** ⏳ PENDING

---

### Test 5: Task Execution (OCR)

**Test:** Execute OCR task với test invoice

**Steps:**
1. Create test invoice trong database
2. Queue OCR task
3. Monitor task execution
4. Verify OCR result

**Expected Result:**
- Task queued successfully
- Task processed by worker
- OCR result stored trong database
- Invoice status updated

**Actual Result:**
- ⏳ Testing...

**Status:** ⏳ PENDING

---

### Test 6: Task Execution (LLM Extraction)

**Test:** Execute LLM extraction task

**Steps:**
1. Use invoice với OCR text
2. Queue LLM extraction task
3. Monitor task execution
4. Verify extracted data

**Expected Result:**
- Task queued successfully
- Task processed by worker
- Extracted data stored
- Invoice status updated

**Actual Result:**
- ⏳ Testing...

**Status:** ⏳ PENDING

---

### Test 7: Task Pipeline

**Test:** Execute complete pipeline

**Steps:**
1. Create test invoice
2. Queue pipeline task
3. Monitor OCR và extraction
4. Verify complete processing

**Expected Result:**
- Pipeline task queued
- OCR task executed
- LLM extraction executed
- Invoice fully processed

**Actual Result:**
- ⏳ Testing...

**Status:** ⏳ PENDING

---

### Test 8: Error Handling

**Test:** Test error handling với invalid invoice

**Steps:**
1. Queue task với invalid invoice ID
2. Monitor error handling
3. Verify retry logic
4. Check error logging

**Expected Result:**
- Task fails gracefully
- Error logged
- Retry attempted (if configured)
- Invoice status updated to FAILED

**Actual Result:**
- ⏳ Testing...

**Status:** ⏳ PENDING

---

### Test 9: Worker Monitoring

**Test:** Test worker monitoring endpoints

**Endpoints:**
- `GET /api/v1/tasks/queue/status`
- `GET /api/v1/tasks/workers/status`
- `GET /api/v1/tasks/{task_id}`

**Expected Result:**
- Endpoints return proper status
- Worker information accurate
- Queue statistics correct

**Actual Result:**
- ⏳ Testing...

**Status:** ⏳ PENDING

---

### Test 10: Performance

**Test:** Measure task execution performance

**Metrics:**
- Task queue time
- OCR processing time
- LLM extraction time
- Total pipeline time

**Expected Result:**
- Queue time <100ms
- OCR time <30s (CPU) or <10s (GPU)
- LLM extraction time <30s
- Pipeline time <60s

**Actual Result:**
- ⏳ Testing...

**Status:** ⏳ PENDING

---

## Test Results Summary

| Test | Status | Notes |
|------|--------|-------|
| Worker Connection | ⏳ PENDING | - |
| Task Registration | ⏳ PENDING | - |
| Queue Status | ⏳ PENDING | - |
| Worker Status | ⏳ PENDING | - |
| OCR Task Execution | ⏳ PENDING | - |
| LLM Task Execution | ⏳ PENDING | - |
| Pipeline Execution | ⏳ PENDING | - |
| Error Handling | ⏳ PENDING | - |
| Worker Monitoring | ⏳ PENDING | - |
| Performance | ⏳ PENDING | - |

## Issues Found

### Issue 1: Worker Startup
- **Status:** ⏳ Testing
- **Description:** Verifying workers start correctly
- **Resolution:** - 

### Issue 2: Task Execution
- **Status:** ⏳ Testing
- **Description:** Testing actual task execution
- **Resolution:** -

## Next Steps

1. **Complete Worker Testing:**
   - Verify worker startup
   - Test task registration
   - Test task execution

2. **Performance Testing:**
   - Measure task execution times
   - Test với multiple concurrent tasks
   - Monitor resource usage

3. **Error Scenario Testing:**
   - Test với invalid inputs
   - Test với service failures
   - Verify retry logic

## Recommendations

1. **Before Production:**
   - Complete all runtime tests
   - Performance tuning
   - Error scenario testing
   - Load testing

2. **Monitoring:**
   - Setup Flower dashboard
   - Monitor worker health
   - Track task success rates
   - Alert on failures

---

**Test Status:** ⏳ **IN PROGRESS**  
**Last Updated:** 2025-01-XX

