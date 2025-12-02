# Phase 3: Celery Workers & Task Queue

## Tổng quan
- **Thời gian dự kiến**: 1-2 tuần
- **Mục tiêu**: Implement Celery workers cho background processing, task queue management, và async invoice processing
- **Phụ thuộc**: Phase 2 (Backend Core Services) - ✅ Completed

## Tóm tắt Kết quả Đã Thực hiện

### Phase 2: Backend Core Services ✅
- [x] Phase 2 đã hoàn thành
- [x] Các deliverables đã được tạo ra:
  - [x] FastAPI application với routing và middleware
  - [x] OCR Service với PaddleOCR integration
  - [x] LLM Service với Ollama integration
  - [x] Extraction và Validation services
  - [x] Database client và repository
  - [x] REST API endpoints
- [x] Các vấn đề đã được resolve:
  - [x] Service integration completed
  - [x] API endpoints working

### Kết quả Hiện tại
- [x] Các component đã sẵn sàng:
  - [x] OCR Service ready để integrate với Celery
  - [x] LLM Service ready để integrate với Celery
  - [x] Database repository ready
  - [x] MinIO service ready
- [x] Các dependencies đã được setup:
  - [x] Redis message broker (running)
  - [x] PostgreSQL database (running)
  - [x] Celery dependencies trong requirements.txt

## Kế hoạch Chi tiết

### Task 1: Celery Application Setup

#### Yêu cầu Chức năng
- **Mô tả**: Setup Celery application với Redis broker và result backend
- **Input**: Celery configuration
- **Output**: Celery app instance ready để define tasks
- **API/Interface**: 
  - `backend/app/worker/celery_app.py` - Celery application
  - `backend/app/worker/config.py` - Worker configuration
- **Dependencies**: Celery, Redis, asyncpg

#### Yêu cầu Chất lượng
- **Performance**: 
  - Task queue latency: <100ms
  - Worker startup time: <5s
- **Reliability**: 
  - Connection pooling cho Redis
  - Retry logic cho failed connections
  - Health checks cho workers
- **Security**: 
  - Task serialization security
  - Worker isolation

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: Celery app initialization
  - **Input**: Celery configuration
  - **Expected Output**: Celery app instance created successfully
  - **Priority**: High
  
- [ ] **Test Case 2**: Redis connection
  - **Input**: Redis URL
  - **Expected Output**: Connection established
  - **Priority**: High

##### Integration Tests
- [ ] **Integration Test 1**: Celery worker startup
  - **Scenario**: Start Celery worker
  - **Steps**: 
    1. Start worker process
    2. Check worker status
  - **Expected Result**: Worker starts và connects to Redis
  - **Priority**: High

### Task 2: OCR Processing Task

#### Yêu cầu Chức năng
- **Mô tả**: Celery task để process invoice images với OCR
- **Input**: Invoice ID hoặc image path
- **Output**: OCR result stored trong database
- **API/Interface**: 
  - `process_ocr_task.delay(invoice_id: UUID) -> AsyncResult`
  - `process_ocr_task.apply_async(args=[invoice_id], ...)`
- **Dependencies**: OCR Service, Database Repository, MinIO Service

#### Yêu cầu Chất lượng
- **Performance**: 
  - Processing time: <10s/image (GPU), <30s/image (CPU)
  - Task queue throughput: 10+ tasks/minute
- **Reliability**: 
  - Retry logic với exponential backoff
  - Error handling và logging
  - Task state tracking
- **Accuracy**: 
  - OCR accuracy maintained (>95%)

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: OCR task execution
  - **Input**: Valid invoice ID
  - **Expected Output**: OCR result stored trong database
  - **Priority**: High
  
- [ ] **Test Case 2**: OCR task với invalid invoice
  - **Input**: Invalid invoice ID
  - **Expected Output**: Task fails gracefully với error message
  - **Priority**: High

- [ ] **Test Case 3**: OCR task retry logic
  - **Input**: Simulate OCR failure
  - **Expected Output**: Task retries up to max_retries
  - **Priority**: Medium

##### Integration Tests
- [ ] **Integration Test 1**: Complete OCR processing flow
  - **Scenario**: Process invoice từ upload đến OCR completion
  - **Steps**: 
    1. Upload invoice image
    2. Queue OCR task
    3. Worker processes task
    4. Verify OCR result trong database
  - **Expected Result**: Invoice processed và OCR text stored
  - **Priority**: High

##### Performance Tests
- [ ] **Performance Test 1**: OCR task throughput
  - **Metric**: Tasks processed per minute
  - **Target**: 10+ tasks/minute
  - **Method**: Queue multiple tasks và measure processing rate

### Task 3: LLM Extraction Task

#### Yêu cầu Chức năng
- **Mô tả**: Celery task để extract structured data từ OCR text với LLM
- **Input**: Invoice ID (OCR text từ database)
- **Output**: Extracted data stored trong database
- **API/Interface**: 
  - `process_llm_extraction_task.delay(invoice_id: UUID) -> AsyncResult`
- **Dependencies**: LLM Service, Extraction Service, Validation Service, Database Repository

#### Yêu cầu Chất lượng
- **Performance**: 
  - Processing time: <30s per invoice
  - Task queue throughput: 5+ tasks/minute
- **Reliability**: 
  - Retry logic cho LLM API failures
  - Timeout handling
  - Error recovery
- **Accuracy**: 
  - Extraction accuracy maintained (>90%)

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: LLM extraction task execution
  - **Input**: Invoice ID với OCR text
  - **Expected Output**: Extracted data stored trong database
  - **Priority**: High
  
- [ ] **Test Case 2**: LLM extraction với empty OCR text
  - **Input**: Invoice ID without OCR text
  - **Expected Output**: Task fails với appropriate error
  - **Priority**: High

- [ ] **Test Case 3**: LLM extraction retry logic
  - **Input**: Simulate LLM API failure
  - **Expected Output**: Task retries với exponential backoff
  - **Priority**: Medium

##### Integration Tests
- [ ] **Integration Test 1**: Complete extraction flow
  - **Scenario**: Extract data từ OCR text
  - **Steps**: 
    1. Invoice có OCR text
    2. Queue LLM extraction task
    3. Worker processes task
    4. Verify extracted data trong database
  - **Expected Result**: Structured data extracted và stored
  - **Priority**: High

### Task 4: Task Queue Management

#### Yêu cầu Chức năng
- **Mô tả**: Implement task queue management, prioritization, và monitoring
- **Input**: Task management operations
- **Output**: Queue status, task status, metrics
- **API/Interface**: 
  - `get_queue_status() -> dict`
  - `get_task_status(task_id: str) -> dict`
  - `cancel_task(task_id: str) -> bool`
  - `retry_task(task_id: str) -> bool`
- **Dependencies**: Celery, Redis, Flower (optional)

#### Yêu cầu Chất lượng
- **Performance**: 
  - Queue status query: <100ms
  - Task status query: <50ms
- **Reliability**: 
  - Accurate task state tracking
  - Queue monitoring
- **Usability**: 
  - Clear task status messages
  - Queue metrics và statistics

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: Get queue status
  - **Input**: Queue name
  - **Expected Output**: Queue status với pending/active/completed counts
  - **Priority**: High
  
- [ ] **Test Case 2**: Get task status
  - **Input**: Task ID
  - **Expected Output**: Task status (PENDING, STARTED, SUCCESS, FAILURE)
  - **Priority**: High

- [ ] **Test Case 3**: Cancel task
  - **Input**: Task ID
  - **Expected Output**: Task cancelled successfully
  - **Priority**: Medium

##### Integration Tests
- [ ] **Integration Test 1**: Task lifecycle tracking
  - **Scenario**: Track task từ queue đến completion
  - **Steps**: 
    1. Queue task
    2. Monitor task status
    3. Verify completion
  - **Expected Result**: Task status updates correctly
  - **Priority**: High

### Task 5: Result Backend Setup

#### Yêu cầu Chức năng
- **Mô tả**: Configure result backend để store task results
- **Input**: Result backend configuration
- **Output**: Task results stored và retrievable
- **API/Interface**: 
  - Result backend configured trong Celery app
  - Results accessible via task ID
- **Dependencies**: Redis, Celery

#### Yêu cầu Chất lượng
- **Performance**: 
  - Result storage: <50ms
  - Result retrieval: <50ms
- **Reliability**: 
  - Result persistence
  - Result expiration management
- **Security**: 
  - Result data sanitization

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: Store task result
  - **Input**: Task result data
  - **Expected Output**: Result stored trong backend
  - **Priority**: High
  
- [ ] **Test Case 2**: Retrieve task result
  - **Input**: Task ID
  - **Expected Output**: Result retrieved successfully
  - **Priority**: High

##### Integration Tests
- [ ] **Integration Test 1**: Result backend persistence
  - **Scenario**: Store và retrieve task results
  - **Steps**: 
    1. Complete task
    2. Store result
    3. Retrieve result later
  - **Expected Result**: Result persisted và retrievable
  - **Priority**: High

### Task 6: Retry và Error Handling

#### Yêu cầu Chức năng
- **Mô tả**: Implement comprehensive retry logic và error handling cho tasks
- **Input**: Task execution với potential failures
- **Output**: Tasks retry automatically hoặc fail gracefully
- **API/Interface**: 
  - Retry decorators và configuration
  - Error handlers
  - Failure callbacks
- **Dependencies**: Celery, logging

#### Yêu cầu Chất lượng
- **Performance**: 
  - Retry delay: Exponential backoff
  - Max retries: Configurable per task type
- **Reliability**: 
  - All errors logged
  - Failed tasks tracked
  - Dead letter queue support
- **Usability**: 
  - Clear error messages
  - Error categorization

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: Task retry với transient error
  - **Input**: Task với transient failure
  - **Expected Output**: Task retries và succeeds
  - **Priority**: High
  
- [ ] **Test Case 2**: Task failure với permanent error
  - **Input**: Task với permanent failure
  - **Expected Output**: Task fails after max retries
  - **Priority**: High

- [ ] **Test Case 3**: Error logging
  - **Input**: Task failure
  - **Expected Output**: Error logged với context
  - **Priority**: Medium

##### Integration Tests
- [ ] **Integration Test 1**: Retry flow với real failures
  - **Scenario**: Simulate various failure scenarios
  - **Steps**: 
    1. Cause transient failure
    2. Verify retry
    3. Cause permanent failure
    4. Verify failure handling
  - **Expected Result**: Retry logic works correctly
  - **Priority**: High

### Task 7: Worker Monitoring

#### Yêu cầu Chức năng
- **Mô tả**: Implement worker health checks và monitoring
- **Input**: Worker status queries
- **Output**: Worker health status và metrics
- **API/Interface**: 
  - `get_worker_status() -> dict`
  - `get_worker_stats() -> dict`
  - Health check endpoints
- **Dependencies**: Celery, Flower (optional), Prometheus (optional)

#### Yêu cầu Chất lượng
- **Performance**: 
  - Status query: <100ms
- **Reliability**: 
  - Accurate worker status
  - Health check reliability
- **Usability**: 
  - Clear monitoring dashboard
  - Alerting support

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: Get worker status
  - **Input**: Worker name
  - **Expected Output**: Worker status (ONLINE, OFFLINE, BUSY)
  - **Priority**: High
  
- [ ] **Test Case 2**: Get worker statistics
  - **Input**: Worker name
  - **Expected Output**: Statistics (tasks processed, success rate, etc.)
  - **Priority**: Medium

##### Integration Tests
- [ ] **Integration Test 1**: Worker monitoring với multiple workers
  - **Scenario**: Monitor multiple workers
  - **Steps**: 
    1. Start multiple workers
    2. Query worker status
    3. Verify all workers reported
  - **Expected Result**: All workers monitored correctly
  - **Priority**: Medium

### Task 8: API Integration với Celery

#### Yêu cầu Chức năng
- **Mô tả**: Integrate Celery tasks vào FastAPI endpoints
- **Input**: API requests
- **Output**: Tasks queued và status returned
- **API/Interface**: 
  - Update `/api/v1/invoices/upload` để queue OCR task
  - Add `/api/v1/tasks/{task_id}` endpoint
  - Add `/api/v1/tasks/{task_id}/status` endpoint
- **Dependencies**: FastAPI, Celery

#### Yêu cầu Chất lượng
- **Performance**: 
  - Task queue time: <100ms
  - Status query: <50ms
- **Reliability**: 
  - Task queuing reliability
  - Status accuracy
- **Usability**: 
  - Clear API responses
  - Task progress tracking

#### Test Cases

##### Integration Tests
- [ ] **Integration Test 1**: Upload invoice và queue OCR task
  - **Scenario**: Upload invoice triggers OCR task
  - **Steps**: 
    1. POST /api/v1/invoices/upload
    2. Verify task queued
    3. Check task status
  - **Expected Result**: Task queued và status returned
  - **Priority**: High

- [ ] **Integration Test 1**: Get task status via API
  - **Scenario**: Query task status
  - **Steps**: 
    1. Queue task
    2. GET /api/v1/tasks/{task_id}/status
    3. Verify status
  - **Expected Result**: Task status returned correctly
  - **Priority**: High

##### E2E Tests
- [ ] **E2E Test 1**: Complete invoice processing flow
  - **User Story**: User uploads invoice và gets processed result
  - **Steps**: 
    1. Upload invoice image
    2. OCR task processes image
    3. LLM extraction task processes OCR text
    4. Get final invoice data
  - **Expected Result**: Invoice fully processed
  - **Priority**: High

## Deliverables

### Code
- [ ] `backend/app/worker/celery_app.py`: Celery application configuration
- [ ] `backend/app/worker/config.py`: Worker configuration
- [ ] `backend/app/worker/tasks.py`: Celery tasks (OCR, LLM extraction)
- [ ] `backend/app/worker/utils.py`: Worker utilities
- [ ] `backend/app/api/v1/tasks.py`: Task management API endpoints
- [ ] Update `backend/app/api/v1/invoices.py`: Integrate Celery tasks

### Configuration
- [ ] `docker-compose.yml`: Add Celery worker services
- [ ] `.env.example`: Add Celery configuration variables
- [ ] `backend/app/worker/__init__.py`: Worker package initialization

### Documentation
- [ ] `docs/setup/celery_setup.md`: Celery setup guide
- [ ] `docs/api/tasks.md`: Task API documentation

### Tests
- [ ] `backend/tests/unit/test_celery_tasks.py`: Unit tests cho tasks
- [ ] `backend/tests/integration/test_task_queue.py`: Integration tests
- [ ] `backend/tests/integration/test_worker_monitoring.py`: Worker monitoring tests

## Timeline

| Task | Estimated Time | Dependencies | Status |
|------|---------------|--------------|--------|
| Task 1: Celery Setup | 1-2 days | - | Not Started |
| Task 2: OCR Task | 2-3 days | Task 1 | Not Started |
| Task 3: LLM Extraction Task | 2-3 days | Task 1 | Not Started |
| Task 4: Task Queue Management | 1-2 days | Tasks 2-3 | Not Started |
| Task 5: Result Backend | 1 day | Task 1 | Not Started |
| Task 6: Retry & Error Handling | 1-2 days | Tasks 2-3 | Not Started |
| Task 7: Worker Monitoring | 1-2 days | Task 1 | Not Started |
| Task 8: API Integration | 2-3 days | Tasks 2-3 | Not Started |

**Total Estimated Time:** 11-18 days (~1.5-2.5 weeks)

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Celery configuration issues | High | Medium | Test configuration early, document thoroughly |
| Task queue backlog | Medium | Medium | Monitor queue size, scale workers if needed |
| Worker crashes | High | Low | Implement health checks, auto-restart workers |
| Redis connection issues | High | Low | Connection pooling, retry logic |
| Task result loss | Medium | Low | Result backend persistence, result expiration |
| Performance bottlenecks | Medium | Medium | Profile tasks, optimize slow operations |

## Success Criteria

- [ ] Tất cả functional requirements đã được implement
- [ ] OCR tasks process successfully với >95% success rate
- [ ] LLM extraction tasks process successfully với >90% success rate
- [ ] Task queue management working
- [ ] Retry logic hoạt động đúng
- [ ] Worker monitoring working
- [ ] API integration complete
- [ ] Unit tests coverage >80%
- [ ] Integration tests pass
- [ ] Code review đã được approve
- [ ] Documentation đã được cập nhật
- [ ] Không có blocking issues

## Notes

### Task Prioritization
- OCR tasks: High priority (fast processing)
- LLM extraction tasks: Medium priority (slower processing)
- Background tasks: Low priority (can wait)

### Worker Scaling
- Start với 2-3 workers
- Scale based on queue size
- Separate workers cho OCR và LLM nếu needed

### Monitoring
- Use Flower cho worker monitoring (optional)
- Implement custom monitoring endpoints
- Track task success rates và processing times

### Error Handling Strategy
- Transient errors: Retry với exponential backoff
- Permanent errors: Fail task và log error
- Dead letter queue: Store failed tasks for manual review

