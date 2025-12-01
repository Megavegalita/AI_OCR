# Test OCR System

## Overview
Comprehensive testing commands for the AI OCR Invoice Processing System.

## Quick Test Commands

### Backend Tests
```bash
cd backend

# Run all tests
pytest -v

# Run specific test file
pytest tests/services/test_ocr_service.py -v

# Run with coverage
pytest --cov=app --cov-report=html

# Run integration tests
pytest -k integration -v

# Run E2E tests
pytest -k e2e -v

# Run performance tests
pytest -k performance -v
```

### Frontend Tests
```bash
# PWA tests
cd frontend/pwa
npm test

# Admin dashboard tests
cd frontend/admin
npm test

# Run all frontend tests
npm run test:all
```

### System Health Checks
```bash
# Check API health
curl http://localhost:8000/api/v1/system/health

# Check hardware status
curl http://localhost:8000/api/v1/system/hardware

# Check database connection
docker-compose exec db psql -U postgres -d ai_ocr -c "SELECT 1;"

# Check Redis connection
docker-compose exec redis redis-cli ping

# Check Ollama status
curl http://localhost:11434/api/tags

# Check MinIO status
curl http://localhost:9000/minio/health/live
```

## Test Categories

### 1. Unit Tests

#### OCR Service Tests
```bash
pytest tests/services/test_ocr_service.py -v
```

**Test Cases:**
- Text detection accuracy
- Text recognition accuracy
- Table structure extraction
- Vietnamese character recognition
- Image preprocessing

#### LLM Service Tests
```bash
pytest tests/services/test_llm_service.py -v
```

**Test Cases:**
- Ollama connection
- Prompt generation
- JSON extraction
- Error handling

#### Extraction Service Tests
```bash
pytest tests/services/test_extraction_service.py -v
```

**Test Cases:**
- Field extraction accuracy
- Data normalization
- Validation logic

### 2. Integration Tests

#### API Endpoint Tests
```bash
pytest tests/api/test_invoices.py -v
```

**Test Cases:**
- Upload invoice image
- Get invoice status
- Update invoice data
- Approve invoice
- Export invoice data

#### Worker Task Tests
```bash
pytest tests/worker/test_tasks.py -v
```

**Test Cases:**
- OCR task execution
- AI extraction task
- Error handling and retry
- Task queue management

### 3. E2E Tests

#### Full Invoice Processing Flow
```bash
pytest tests/e2e/test_invoice_flow.py -v
```

**Test Scenarios:**
1. Upload → OCR → Extraction → Review → Approval
2. Error handling flow
3. Batch processing

### 4. Performance Tests

#### Latency Benchmarks
```bash
pytest tests/performance/test_latency.py -v
```

**Metrics:**
- Upload response time (< 2s)
- OCR processing time (< 10s GPU, < 30s CPU)
- AI extraction time (< 5s)
- End-to-end time (< 15s GPU, < 35s CPU)

#### Throughput Tests
```bash
pytest tests/performance/test_throughput.py -v
```

**Metrics:**
- Concurrent uploads (100+)
- Queue processing rate (1000+ invoices/hour)

### 5. Hardware-Specific Tests

#### GPU Tests
```bash
pytest tests/hardware/test_gpu.py -v
```

**Test Cases:**
- GPU detection
- CUDA availability
- GPU memory management
- Performance on GPU

#### Neural Engine Tests (M4 Pro)
```bash
pytest tests/hardware/test_neural_engine.py -v
```

**Test Cases:**
- MPS availability
- Neural Engine utilization
- Performance on Neural Engine

#### CPU Fallback Tests
```bash
pytest tests/hardware/test_cpu.py -v
```

**Test Cases:**
- CPU fallback mechanism
- Performance on CPU
- Memory management

## Test Data

### Sample Invoices
```bash
# Location
test_data/sample_invoices/

# Structure
test_data/
├── sample_invoices/
│   ├── standard/          # Standard format invoices
│   ├── complex/           # Complex layouts
│   ├── low_quality/       # Low quality images
│   └── multi_page/       # Multi-page invoices
└── expected_results/      # Expected extraction results
    └── *.json
```

## Test Commands by Feature

### Invoice Upload
```bash
# Test upload endpoint
curl -X POST http://localhost:8000/api/v1/invoices/upload \
  -H "Authorization: Bearer <token>" \
  -F "file=@test_data/sample_invoices/standard/invoice_001.jpg"

# Test with different formats
pytest tests/api/test_upload.py::test_upload_jpeg -v
pytest tests/api/test_upload.py::test_upload_png -v
pytest tests/api/test_upload.py::test_upload_pdf -v
```

### OCR Processing
```bash
# Test OCR with sample image
python -m pytest tests/services/test_ocr_service.py::test_ocr_vietnamese_text -v

# Test table extraction
pytest tests/services/test_ocr_service.py::test_table_extraction -v

# Test accuracy
pytest tests/services/test_ocr_service.py::test_ocr_accuracy -v
```

### AI Extraction
```bash
# Test extraction with sample OCR text
pytest tests/services/test_extraction_service.py::test_extract_invoice_info -v

# Test normalization
pytest tests/services/test_extraction_service.py::test_normalize_data -v

# Test validation
pytest tests/services/test_extraction_service.py::test_validate_data -v
```

### Review Dashboard
```bash
# Test invoice list
curl http://localhost:8000/api/v1/invoices?status=REVIEW_NEEDED

# Test invoice detail
curl http://localhost:8000/api/v1/invoices/{invoice_id}

# Test approval
curl -X POST http://localhost:8000/api/v1/invoices/{invoice_id}/approve
```

## Continuous Testing

### Watch Mode
```bash
# Backend watch mode
pytest-watch

# Frontend watch mode
npm run test:watch
```

### Pre-commit Hooks
```bash
# Install pre-commit
pip install pre-commit
pre-commit install

# Run pre-commit checks
pre-commit run --all-files
```

## Test Coverage

### Generate Coverage Report
```bash
cd backend
pytest --cov=app --cov-report=html --cov-report=term

# View HTML report
open htmlcov/index.html
```

### Coverage Targets
- Unit tests: >80%
- Integration tests: >70%
- Critical paths: >90%

## Debugging Tests

### Run with Debugger
```bash
# Python debugger
pytest --pdb tests/services/test_ocr_service.py

# VS Code debugger
# Add breakpoint and run "Python: Debug Test"
```

### Verbose Output
```bash
# Very verbose
pytest -vv tests/

# Show print statements
pytest -s tests/

# Show local variables on failure
pytest -l tests/
```

## Performance Profiling

### Profile OCR Processing
```bash
python -m cProfile -o ocr_profile.stats tests/services/test_ocr_service.py
python -m pstats ocr_profile.stats
```

### Memory Profiling
```bash
pip install memory-profiler
python -m memory_profiler tests/services/test_ocr_service.py
```

## References

- Pytest Documentation: https://docs.pytest.org/
- Testing Standards: `standard/python_backend_standards.md`
- Test Data: `test_data/`

