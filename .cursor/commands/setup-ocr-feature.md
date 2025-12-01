# Setup OCR Feature

## Overview
Set up a new feature for the AI OCR Invoice Processing System (FastAPI, Celery, PaddleOCR, Ollama, React PWA, Next.js Admin) from scoping to initial structure.

## Steps

### 1. Define requirements
   - Clarify goal (e.g., invoice upload, OCR processing, AI extraction, review dashboard)
   - Acceptance criteria (OCR accuracy >95%, processing time <10s, extraction accuracy)
   - Technical approach (PaddleOCR config, Ollama model choice, API design)
   - Performance target (latency <10s with GPU, <30s with CPU)
   - Hardware requirements (GPU/CPU/Neural Engine)
   - Config keys required (append to `backend/app/config.py`)

### 2. Create feature branch
   - Branch from main
   - Ensure local environment ready (Python 3.10+, Node.js 18+, Docker)
   - Verify hardware support (NVIDIA GPU, M4 Pro Neural Engine, or CPU)
   - Check database connection (`database/database.json`)
   - Verify Ollama service running

```bash
# Create feature branch
git checkout main
git pull origin main
git checkout -b feature/<short-feature-name>

# Example branch names:
# feature/invoice-upload
# feature/ocr-processing
# feature/ai-extraction
# feature/review-dashboard
# feature/hardware-optimization
```

### 3. Plan architecture
   - Define module boundaries (upload → OCR → AI extraction → validation → storage)
   - Choose runtime interfaces (Pydantic models for API, TypeScript interfaces for frontend)
   - Define async strategy (FastAPI async routes, Celery tasks, Next.js server components)
   - Add config entries and defaults
   - Plan tests (unit for services, integration for API endpoints, E2E for flows)
   - Plan hardware detection and optimization

## Feature Setup Checklist

### Planning
- [ ] Requirements documented in `docs/BRA.md` or PR description
- [ ] Update `backend/app/config.py` if adding configs
- [ ] Update `database/database.json` if adding database configs
- [ ] Success metrics defined (OCR accuracy, extraction accuracy, processing latency)
- [ ] Hardware requirements documented

### Dev Setup
- [ ] Feature branch created
- [ ] Backend dependencies captured in `backend/requirements.txt`
- [ ] Frontend dependencies captured in `frontend/**/package.json`
- [ ] Hardware detected (GPU/Neural Engine/CPU)
- [ ] Docker containers running (PostgreSQL, Redis, MinIO, Ollama)
- [ ] Database connection verified
- [ ] Ollama model pulled (qwen2.5:7b-instruct or llama3.1:8b-instruct)

### Implementation Plan
- [ ] Input/output schema defined (typed dicts or pydantic models)
- [ ] Error handling and logging strategy
- [ ] Celery task definitions
- [ ] Hardware optimization strategy

## Setup Commands

### Create Feature Structure
```bash
# Navigate to project root
cd /Users/autoeyes/Project/autoeyes/AI_OCR

# Create feature branch
git checkout -b feature/<your-feature-name>

# Backend module scaffolding
mkdir -p backend/app/services
mkdir -p backend/app/api
mkdir -p backend/app/worker
mkdir -p backend/tests/services
mkdir -p backend/tests/api
mkdir -p backend/tests/worker

# Frontend PWA scaffolding
mkdir -p frontend/pwa/src/components
mkdir -p frontend/pwa/src/lib
mkdir -p frontend/pwa/src/hooks

# Frontend Admin scaffolding
mkdir -p frontend/admin/app
mkdir -p frontend/admin/components
mkdir -p frontend/admin/lib

# Add backend deps if needed
cd backend
pip install fastapi uvicorn celery redis paddleocr httpx pydantic
pip freeze > requirements.txt

# Add frontend deps if needed
cd ../frontend/pwa
npm install react react-dom vite
npm install jscanify opencv-js

cd ../admin
npm install next react react-dom
npm install @refinedev/core @refinedev/simple-rest
```

### Setup Database
```bash
# Check database config
cat database/database.json

# Test PostgreSQL connection
docker-compose exec db psql -U postgres -d ai_ocr -c "SELECT version();"

# Test Redis connection
docker-compose exec redis redis-cli ping

# Test MinIO connection
docker-compose exec minio mc admin info local
```

### Setup Ollama
```bash
# Check Ollama status
docker-compose exec ollama ollama list

# Pull model if needed
docker-compose exec ollama ollama pull qwen2.5:7b-instruct

# Test Ollama API
curl http://localhost:11434/api/tags
```

### Setup Testing
```bash
# Unit tests for pure logic (OCR, extraction, validation)
cd backend
pytest -q

# Integration tests for API endpoints
pytest -q -k integration

# E2E tests for full flow
pytest -q -k e2e
```

## Feature Template Structure (Suggested)

```
backend/
  app/
    services/
      ocr_service.py          # PaddleOCR service
      llm_service.py          # Ollama LLM service
      extraction_service.py   # Information extraction
      validation_service.py   # Data validation
    api/
      invoices.py             # Invoice endpoints
      health.py               # Health check
    worker/
      tasks.py                # Celery tasks (OCR, extraction)
    utils/
      hardware_detector.py    # Hardware detection
      file_storage.py         # MinIO client
  tests/
    services/
      test_ocr_service.py
      test_llm_service.py
    api/
      test_invoices.py
    worker/
      test_tasks.py

frontend/
  pwa/
    src/
      components/
        CameraCapture.tsx
        DocumentScanner.tsx   # jscanify integration
        ImagePreview.tsx
      lib/
        ocr-client.ts
        api-client.ts
      hooks/
        use-camera.ts
        use-upload.ts
  admin/
    app/
      invoices/
        page.tsx             # Invoice list
        [id]/
          page.tsx           # Invoice detail
    components/
      InvoiceList.tsx
      InvoiceDetail.tsx
      InvoiceReview.tsx      # Side-by-side review
    lib/
      api-client.ts
```

## Documentation Requirements

Include in PR or module docstrings:
- [ ] Problem statement and assumptions
- [ ] OCR model choices (PaddleOCR config)
- [ ] LLM model choices (Ollama model)
- [ ] Hardware optimization strategy
- [ ] Async/await patterns and error handling
- [ ] Config keys and defaults
- [ ] Metrics to validate (OCR accuracy, extraction accuracy, latency)

## Implementation Checklist

### Phase 1: Structure
- [ ] Create modules and typed interfaces
- [ ] Add minimal stub functions with type hints
- [ ] Wire logging and error types
- [ ] Setup hardware detection

### Phase 2: Core Logic
- [ ] Implement OCR service with PaddleOCR
- [ ] Implement LLM service with Ollama
- [ ] Implement extraction logic
- [ ] Implement validation logic
- [ ] Use async/await for I/O operations
- [ ] Optimize for available hardware (GPU/Neural Engine/CPU)
- [ ] Implement proper error handling and logging

### Phase 3: Integration
- [ ] Connect backend services via FastAPI dependencies
- [ ] Create Celery tasks for background processing
- [ ] Integrate frontend components with backend APIs
- [ ] Add API endpoints with proper validation
- [ ] Test end-to-end flows

### Phase 4: Testing
- [ ] Unit tests for utilities and services
- [ ] Integration tests with sample invoices
- [ ] Performance tests (latency benchmarks)
- [ ] Hardware-specific tests

### Phase 5: Docs
- [ ] Update README/plan docs if behavior or configs change
- [ ] Add usage examples
- [ ] Document hardware requirements

## Questions to Answer Before Starting

- What input format and output artifacts are required?
- What accuracy metric will validate success? (OCR accuracy >95%, extraction accuracy)
- What are acceptable latency targets? (<10s with GPU, <30s with CPU)
- How will async operations be handled? (FastAPI async, Celery tasks, Next.js server components)
- How will failures be logged and retried?
- How will images be stored and accessed? (MinIO with presigned URLs)
- What hardware will be used? (GPU/Neural Engine/CPU)

## Next Steps After Setup

1. Implement incrementally with tests
2. Profile performance and adjust batch sizes/queues
3. Optimize for target hardware
4. Prepare PR with benchmarks and sample outputs

## References

- BRA: `docs/BRA.md`
- SA: `docs/SA.md`
- Ollama Integration: `docs/ollama_integration.md`
- Database Config: `database/database.json`
- FastAPI: https://fastapi.tiangolo.com/
- PaddleOCR: https://github.com/PaddlePaddle/PaddleOCR
- Ollama: https://ollama.ai/docs
- Celery: https://docs.celeryq.dev/

