# Phase 2: Backend Core Services

## Tổng quan
- **Thời gian dự kiến**: 2-3 tuần
- **Mục tiêu**: Implement các core services cho OCR processing, LLM extraction, validation và FastAPI application structure
- **Phụ thuộc**: Phase 1 (Setup & Infrastructure) - ✅ Completed

## Tóm tắt Kết quả Đã Thực hiện

### Phase 1: Setup & Infrastructure ✅
- [x] Phase 1 đã hoàn thành
- [x] Các deliverables đã được tạo ra:
  - [x] Docker Compose với PostgreSQL, Redis, MinIO, Ollama
  - [x] Database schema với 4 tables và 27 indexes
  - [x] Development environment setup
  - [x] Code quality tools configured
- [x] Các vấn đề đã được resolve:
  - [x] Database migration issues fixed
  - [x] Docker Compose version warning fixed

### Kết quả Hiện tại
- [x] Các component đã sẵn sàng:
  - [x] PostgreSQL database với schema
  - [x] Redis message queue
  - [x] MinIO object storage
  - [x] Ollama LLM service (API accessible)
- [x] Các dependencies đã được setup:
  - [x] Python virtual environment structure
  - [x] FastAPI dependencies trong requirements.txt
  - [x] Database connection config

## Kế hoạch Chi tiết

### Task 1: FastAPI Application Structure

#### Yêu cầu Chức năng
- **Mô tả**: Tạo FastAPI application structure với routing, middleware, error handling
- **Input**: HTTP requests
- **Output**: JSON responses
- **API/Interface**: 
  - `/api/v1/health` - Health check endpoint
  - `/api/v1/invoices` - Invoice management endpoints
  - `/api/v1/system` - System information endpoints
- **Dependencies**: FastAPI, Uvicorn, Pydantic

#### Yêu cầu Chất lượng
- **Performance**: 
  - Response time: <100ms cho health check
  - Response time: <500ms cho simple queries
- **Reliability**: 
  - Error handling cho tất cả endpoints
  - Proper HTTP status codes
- **Security**: 
  - CORS middleware configured
  - Input validation với Pydantic
- **Usability**: 
  - Auto-generated API documentation (Swagger/OpenAPI)
  - Clear error messages

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: Health check endpoint
  - **Input**: GET `/api/v1/health`
  - **Expected Output**: `{"status": "healthy", "services": {...}}`
  - **Priority**: High
  
- [ ] **Test Case 2**: Invalid endpoint
  - **Input**: GET `/api/v1/invalid`
  - **Expected Output**: 404 Not Found
  - **Priority**: Medium

##### Integration Tests
- [ ] **Integration Test 1**: Application startup
  - **Scenario**: Start FastAPI application
  - **Steps**: 
    1. Start application
    2. Check health endpoint
  - **Expected Result**: Application starts successfully, health check returns 200
  - **Priority**: High

### Task 2: OCR Service (PaddleOCR Integration)

#### Yêu cầu Chức năng
- **Mô tả**: Integrate PaddleOCR để extract text từ invoice images
- **Input**: Image file (JPEG, PNG) hoặc image path
- **Output**: Raw OCR text với bounding boxes và confidence scores
- **API/Interface**: 
  - `OCRService.process_image(image_path: str) -> OCRResult`
  - `OCRService.process_image_bytes(image_bytes: bytes) -> OCRResult`
- **Dependencies**: PaddleOCR, OpenCV, NumPy

#### Yêu cầu Chất lượng
- **Performance**: 
  - Processing time: <10s/image (GPU), <30s/image (CPU)
- **Accuracy**: 
  - OCR accuracy: >95% cho Vietnamese text
  - Table detection accuracy: >90%
- **Reliability**: 
  - Handle corrupted images
  - Handle unsupported formats
  - Error logging
- **Security**: 
  - Validate image file types
  - Size limits

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: Process valid invoice image
  - **Input**: Sample invoice image (JPEG)
  - **Expected Output**: OCRResult với text và bounding boxes
  - **Priority**: High
  
- [ ] **Test Case 2**: Process invalid image format
  - **Input**: Invalid file format
  - **Expected Output**: Raise appropriate exception
  - **Priority**: High

- [ ] **Test Case 3**: Process corrupted image
  - **Input**: Corrupted image file
  - **Expected Output**: Handle gracefully với error message
  - **Priority**: Medium

##### Integration Tests
- [ ] **Integration Test 1**: OCR với Vietnamese text
  - **Scenario**: Process Vietnamese invoice
  - **Steps**: 
    1. Load Vietnamese invoice image
    2. Process với OCR service
    3. Verify text extraction
  - **Expected Result**: Vietnamese text extracted correctly (>95% accuracy)
  - **Priority**: High

- [ ] **Integration Test 2**: Table structure detection
  - **Scenario**: Process invoice với table
  - **Steps**: 
    1. Load invoice với table
    2. Process với PP-Structure
    3. Verify table structure
  - **Expected Result**: Table structure detected correctly
  - **Priority**: High

##### Performance Tests
- [ ] **Performance Test 1**: Processing time
  - **Metric**: Processing time per image
  - **Target**: <10s (GPU), <30s (CPU)
  - **Method**: Process 10 sample images và measure average time

### Task 3: LLM Service (Ollama Integration)

#### Yêu cầu Chức năng
- **Mô tả**: Integrate Ollama LLM để extract structured information từ OCR text
- **Input**: OCR text (raw text từ OCR service)
- **Output**: Structured JSON data theo invoice schema
- **API/Interface**: 
  - `LLMService.extract_invoice_data(ocr_text: str) -> InvoiceData`
  - `LLMService.extract_invoice_data_with_retry(ocr_text: str, max_retries: int = 3) -> InvoiceData`
- **Dependencies**: Ollama Python client, Pydantic models

#### Yêu cầu Chất lượng
- **Performance**: 
  - Extraction time: <30s per invoice
  - Retry logic với exponential backoff
- **Accuracy**: 
  - Extraction accuracy: >90%
  - Field completion rate: >85%
- **Reliability**: 
  - Handle LLM API failures
  - Retry logic
  - Fallback strategies
- **Security**: 
  - Input sanitization
  - Output validation

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: Extract invoice data từ valid OCR text
  - **Input**: Sample OCR text từ invoice
  - **Expected Output**: InvoiceData object với structured fields
  - **Priority**: High
  
- [ ] **Test Case 2**: Handle empty OCR text
  - **Input**: Empty string
  - **Expected Output**: Raise appropriate exception
  - **Priority**: High

- [ ] **Test Case 3**: Retry logic
  - **Input**: Simulate LLM API failure
  - **Expected Output**: Retry up to max_retries times
  - **Priority**: Medium

##### Integration Tests
- [ ] **Integration Test 1**: LLM extraction với Qwen2.5 model
  - **Scenario**: Extract data từ OCR text
  - **Steps**: 
    1. Get OCR text từ sample invoice
    2. Call LLM service
    3. Verify extracted data structure
  - **Expected Result**: Structured data extracted correctly (>90% accuracy)
  - **Priority**: High

- [ ] **Integration Test 2**: Handle LLM API timeout
  - **Scenario**: LLM API timeout
  - **Steps**: 
    1. Simulate timeout
    2. Verify retry logic
  - **Expected Result**: Retry logic works correctly
  - **Priority**: Medium

##### Performance Tests
- [ ] **Performance Test 1**: Extraction time
  - **Metric**: Time to extract structured data
  - **Target**: <30s per invoice
  - **Method**: Process 10 OCR texts và measure average time

### Task 4: Extraction Service

#### Yêu cầu Chức năng
- **Mô tả**: Service để parse và normalize extracted data từ LLM
- **Input**: Raw extracted data từ LLM
- **Output**: Normalized InvoiceData object
- **API/Interface**: 
  - `ExtractionService.normalize_data(raw_data: dict) -> InvoiceData`
  - `ExtractionService.map_fields(raw_data: dict) -> InvoiceData`
- **Dependencies**: Pydantic models, dateutil, regex

#### Yêu cầu Chất lượng
- **Performance**: 
  - Normalization time: <100ms per invoice
- **Accuracy**: 
  - Field mapping accuracy: >95%
- **Reliability**: 
  - Handle missing fields
  - Handle invalid data formats
- **Usability**: 
  - Clear error messages cho invalid data

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: Normalize valid extracted data
  - **Input**: Valid raw data từ LLM
  - **Expected Output**: Normalized InvoiceData object
  - **Priority**: High
  
- [ ] **Test Case 2**: Handle missing required fields
  - **Input**: Data với missing required fields
  - **Expected Output**: Handle gracefully với default values hoặc errors
  - **Priority**: High

- [ ] **Test Case 3**: Date normalization
  - **Input**: Various date formats
  - **Expected Output**: Normalized dates
  - **Priority**: Medium

### Task 5: Validation Service

#### Yêu cầu Chức năng
- **Mô tả**: Service để validate và normalize invoice data
- **Input**: InvoiceData object
- **Output**: Validated InvoiceData với confidence scores
- **API/Interface**: 
  - `ValidationService.validate_invoice(invoice_data: InvoiceData) -> ValidationResult`
  - `ValidationService.calculate_confidence(invoice_data: InvoiceData) -> float`
  - `ValidationService.validate_tax_id(tax_id: str) -> bool`
  - `ValidationService.validate_totals(invoice_data: InvoiceData) -> bool`
- **Dependencies**: Pydantic validators, regex

#### Yêu cầu Chất lượng
- **Performance**: 
  - Validation time: <50ms per invoice
- **Accuracy**: 
  - Tax ID validation accuracy: 100%
  - Math validation accuracy: 100%
- **Reliability**: 
  - Handle edge cases
  - Clear validation error messages

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: Validate valid invoice data
  - **Input**: Valid InvoiceData object
  - **Expected Output**: ValidationResult với is_valid=True
  - **Priority**: High
  
- [ ] **Test Case 2**: Validate tax ID format
  - **Input**: Various tax ID formats
  - **Expected Output**: Correct validation results
  - **Priority**: High

- [ ] **Test Case 3**: Validate math totals
  - **Input**: InvoiceData với totals
  - **Expected Output**: Verify total_amount = pre_tax + tax_amount
  - **Priority**: High

- [ ] **Test Case 4**: Calculate confidence score
  - **Input**: InvoiceData với various confidence levels
  - **Expected Output**: Confidence score between 0-1
  - **Priority**: Medium

### Task 6: Database Client & Models

#### Yêu cầu Chức năng
- **Mô tả**: Database client và Pydantic models cho invoice operations
- **Input**: Database operations (CRUD)
- **Output**: Database records
- **API/Interface**: 
  - `InvoiceRepository.create(invoice_data: InvoiceData) -> Invoice`
  - `InvoiceRepository.get_by_id(invoice_id: UUID) -> Invoice`
  - `InvoiceRepository.update(invoice_id: UUID, updates: dict) -> Invoice`
  - `InvoiceRepository.list(filters: dict) -> List[Invoice]`
- **Dependencies**: asyncpg, SQLAlchemy (optional), Pydantic

#### Yêu cầu Chất lượng
- **Performance**: 
  - Query time: <100ms cho simple queries
  - Query time: <500ms cho complex queries với filters
- **Reliability**: 
  - Connection pooling
  - Transaction management
  - Error handling
- **Security**: 
  - SQL injection prevention
  - Input sanitization

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: Create invoice record
  - **Input**: InvoiceData object
  - **Expected Output**: Invoice record created trong database
  - **Priority**: High
  
- [ ] **Test Case 2**: Get invoice by ID
  - **Input**: Valid invoice ID
  - **Expected Output**: Invoice object
  - **Priority**: High

- [ ] **Test Case 3**: Update invoice
  - **Input**: Invoice ID và updates
  - **Expected Output**: Updated invoice record
  - **Priority**: High

##### Integration Tests
- [ ] **Integration Test 1**: Database operations với real database
  - **Scenario**: CRUD operations
  - **Steps**: 
    1. Create invoice
    2. Read invoice
    3. Update invoice
    4. Delete invoice
  - **Expected Result**: All operations succeed
  - **Priority**: High

### Task 7: API Endpoints

#### Yêu cầu Chức năng
- **Mô tả**: Implement REST API endpoints cho invoice management
- **Input**: HTTP requests
- **Output**: JSON responses
- **API/Interface**: 
  - `POST /api/v1/invoices/upload` - Upload invoice image
  - `GET /api/v1/invoices/{id}` - Get invoice details
  - `GET /api/v1/invoices` - List invoices với filters
  - `PUT /api/v1/invoices/{id}` - Update invoice
  - `POST /api/v1/invoices/{id}/approve` - Approve invoice
  - `GET /api/v1/invoices/{id}/export` - Export invoice data
- **Dependencies**: FastAPI, Pydantic, file upload handling

#### Yêu cầu Chất lượng
- **Performance**: 
  - Upload endpoint: Handle files up to 10MB
  - Response time: <500ms cho most endpoints
- **Reliability**: 
  - Proper error handling
  - Input validation
- **Security**: 
  - File type validation
  - File size limits
  - Rate limiting (future)

#### Test Cases

##### Integration Tests
- [ ] **Integration Test 1**: Upload invoice image
  - **Scenario**: Upload invoice image và process
  - **Steps**: 
    1. POST /api/v1/invoices/upload với image file
    2. Verify response với invoice ID
    3. Check invoice created trong database
  - **Expected Result**: Invoice uploaded và processed successfully
  - **Priority**: High

- [ ] **Integration Test 2**: Get invoice details
  - **Scenario**: Retrieve invoice details
  - **Steps**: 
    1. Create invoice
    2. GET /api/v1/invoices/{id}
    3. Verify response data
  - **Expected Result**: Invoice details returned correctly
  - **Priority**: High

- [ ] **Integration Test 3**: List invoices với filters
  - **Scenario**: Filter invoices
  - **Steps**: 
    1. Create multiple invoices
    2. GET /api/v1/invoices?status=PENDING
    3. Verify filtered results
  - **Expected Result**: Only PENDING invoices returned
  - **Priority**: Medium

##### E2E Tests
- [ ] **E2E Test 1**: Complete invoice processing flow
  - **User Story**: User uploads invoice và gets processed result
  - **Steps**: 
    1. Upload invoice image
    2. Wait for processing
    3. Get invoice details
    4. Verify extracted data
  - **Expected Result**: Invoice processed và data extracted correctly
  - **Priority**: High

## Deliverables

### Code
- [ ] `backend/app/main.py`: FastAPI application entry point
- [ ] `backend/app/config.py`: Configuration management
- [ ] `backend/app/models/`: Pydantic models (invoice, OCR, extraction)
- [ ] `backend/app/services/ocr_service.py`: OCR service với PaddleOCR
- [ ] `backend/app/services/llm_service.py`: LLM service với Ollama
- [ ] `backend/app/services/extraction_service.py`: Extraction service
- [ ] `backend/app/services/validation_service.py`: Validation service
- [ ] `backend/app/api/v1/`: API endpoints (invoices, health, system)
- [ ] `backend/app/db/`: Database client và repository
- [ ] `backend/app/utils/`: Utility functions

### Documentation
- [ ] `docs/api/`: API documentation
- [ ] `docs/services/`: Service documentation
- [ ] Update `README.md` với setup instructions

### Tests
- [ ] `backend/tests/unit/`: Unit tests cho services
- [ ] `backend/tests/integration/`: Integration tests
- [ ] `backend/tests/fixtures/`: Test fixtures và sample data

### Configuration
- [ ] `backend/app/config/settings.py`: Application settings
- [ ] Update `.env.example` với new environment variables

## Timeline

| Task | Estimated Time | Dependencies | Status |
|------|---------------|--------------|--------|
| Task 1: FastAPI Structure | 2-3 days | - | Not Started |
| Task 2: OCR Service | 3-4 days | Task 1 | Not Started |
| Task 3: LLM Service | 3-4 days | Task 1 | Not Started |
| Task 4: Extraction Service | 2-3 days | Task 3 | Not Started |
| Task 5: Validation Service | 2-3 days | Task 4 | Not Started |
| Task 6: Database Client | 2-3 days | Task 1 | Not Started |
| Task 7: API Endpoints | 3-4 days | Tasks 2-6 | Not Started |

**Total Estimated Time:** 17-24 days (~2.5-3.5 weeks)

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| PaddleOCR installation issues | High | Medium | Test installation early, document troubleshooting |
| Ollama model not available | High | Low | Verify model availability, provide fallback |
| OCR accuracy lower than expected | High | Medium | Test với real invoices early, tune parameters |
| LLM extraction accuracy issues | High | Medium | Improve prompts, add validation, retry logic |
| Performance issues | Medium | Medium | Profile early, optimize bottlenecks |
| Database connection issues | Medium | Low | Test connection early, implement retry logic |

## Success Criteria

- [ ] Tất cả functional requirements đã được implement
- [ ] OCR accuracy >95% trên test dataset
- [ ] LLM extraction accuracy >90%
- [ ] All API endpoints hoạt động và tested
- [ ] Unit tests coverage >80%
- [ ] Integration tests pass
- [ ] Code review đã được approve
- [ ] Documentation đã được cập nhật
- [ ] Không có blocking issues

## Notes

### Hardware Optimization
- OCR service sẽ auto-detect GPU availability
- Fallback to CPU nếu GPU không available
- Future: Support Apple M4 Pro Neural Engine

### Model Configuration
- PaddleOCR Vietnamese model: `vietnamese_server_v2.0`
- Ollama model: `qwen2.5:7b-instruct`
- Model parameters sẽ be tuned based on test results

### Error Handling Strategy
- All services sẽ have comprehensive error handling
- Errors sẽ be logged với context
- User-friendly error messages cho API responses

### Testing Strategy
- Unit tests cho each service
- Integration tests cho service interactions
- E2E tests cho complete workflows
- Performance tests cho critical paths

