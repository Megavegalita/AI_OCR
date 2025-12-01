# Setup New Feature (Face Recognition System)

## Overview
Set up a new feature for the Face Recognition System project (FastAPI, Next.js, Face Recognition, TTS, Vector DB) from scoping to initial structure.

## Steps

### 1. Define requirements
   - Clarify goal (e.g., enrollment flow, recognition pipeline, TTS integration, admin features)
   - Acceptance criteria (accuracy metrics, latency targets, user experience)
   - Technical approach (face models, TTS model, database choice, API design)
   - Performance target (recognition latency < 2s, TTS RTF, memory limits)
   - Config keys required (append to `backend/app/config.py`)

### 2. Create feature branch
   - Branch from main
   - Ensure local environment ready (Python 3.10+, Node.js 18+, Docker)
   - Verify MPS support for Mac M4 Pro (for TTS and face models)
   - Add new dependencies if needed (update `requirements.txt` or `package.json`)

```bash
# Create feature branch
git checkout main
git pull origin main
git checkout -b feature/<short-feature-name>

# Example branch names:
# feature/enrollment-flow
# feature/recognition-pipeline
# feature/tts-integration
# feature/admin-dashboard
# feature/liveness-detection
```

### 3. Plan architecture
   - Define module boundaries (enrollment → face extraction → vector storage | recognition → detection → liveness → matching)
   - Choose runtime interfaces (Pydantic models for API, TypeScript interfaces for frontend)
   - Define async strategy (FastAPI async routes, Next.js server components)
   - Add config entries and defaults
   - Plan tests (unit for services, integration for API endpoints, E2E for flows)

## Feature Setup Checklist

### Planning
- [ ] Requirements documented in `docs/implementation_plan.md` or PR description
- [ ] Update `backend/app/config.py` if adding configs
- [ ] Success metrics defined (e.g., recognition accuracy, TTS latency, enrollment completion rate)

### Dev Setup
- [ ] Feature branch created
- [ ] Backend dependencies captured in `backend/requirements.txt`
- [ ] Frontend dependencies captured in `frontend/package.json`
- [ ] MPS availability verified (`torch.backends.mps.is_available()`)
- [ ] Docker containers running (PostgreSQL, Qdrant)

### Implementation Plan
- [ ] Input/output schema defined (typed dicts or pydantic models)
- [ ] Error handling and logging strategy
- [ ] CLI or module entrypoints

## Setup Commands

### Create Feature Structure
```bash
# Navigate to project root
cd /Users/autoeyes/Project/autoeyes/checkin

# Create feature branch
git checkout -b feature/<your-feature-name>

# Backend module scaffolding
mkdir -p backend/app/services
mkdir -p backend/app/api
mkdir -p backend/tests/services
mkdir -p backend/tests/api

# Frontend component scaffolding
mkdir -p frontend/components
mkdir -p frontend/lib
mkdir -p frontend/app

# Add backend deps if needed
cd backend
pip install fastapi uvicorn transformers torch opencv-python
pip freeze > requirements.txt

# Add frontend deps if needed
cd ../frontend
npm install <package-name>
```

### Setup Testing
```bash
# Unit tests for pure logic (quality scoring, bbox ops)
pytest -q

# Integration tests for small video snippet
pytest -q -k integration
```

## Feature Template Structure (Suggested)

```
backend/
  app/
    services/
      face_detection.py
      face_recognition.py
      liveness_detection.py
      tts_service.py
    api/
      enrollment.py
      recognition.py
      tts.py
    db/
      vector_db.py
      metadata_db.py
    models/
      schemas.py
  tests/
    services/
    api/
frontend/
  app/
    enrollment/
      page.tsx
    recognition/
      page.tsx
  components/
    CameraGuide.tsx
    TTSPlayer.tsx
  lib/
    camera.ts
    tts-client.ts
```

## Documentation Requirements

Include in PR or module docstrings:
- [ ] Problem statement and assumptions
- [ ] Model choices (face detection, recognition, TTS model)
- [ ] Async/await patterns and error handling
- [ ] Config keys and defaults
- [ ] Metrics to validate (recognition accuracy, TTS latency, enrollment success rate)

## Implementation Checklist

### Phase 1: Structure
- [ ] Create modules and typed interfaces
- [ ] Add minimal stub functions with type hints
- [ ] Wire logging and error types

### Phase 2: Core Logic
- [ ] Implement core functions with early-return guards
- [ ] Use async/await for I/O operations
- [ ] Optimize for MPS (Metal Performance Shaders) on Mac M4 Pro
- [ ] Implement proper error handling and logging

### Phase 3: Integration
- [ ] Connect backend services via FastAPI dependencies
- [ ] Integrate frontend components with backend APIs
- [ ] Add API endpoints with proper validation
- [ ] Test end-to-end flows

### Phase 4: Testing
- [ ] Unit tests for utilities and scorers
- [ ] Integration tests with sample video
- [ ] Benchmark basic throughput

### Phase 5: Docs
- [ ] Update README/plan docs if behavior or configs change
- [ ] Add usage examples

## Questions to Answer Before Starting

- What input format and output artifacts are required?
- What accuracy metric will validate success? (recognition accuracy, TTS quality)
- What are acceptable latency targets? (< 2s for recognition)
- How will async operations be handled? (FastAPI async, Next.js server components)
- How will failures be logged and retried?
- How will TTS audio be cached and delivered?

## Next Steps After Setup

1. Implement incrementally with tests
2. Profile performance and adjust batch sizes/queues
3. Prepare PR with benchmarks and sample outputs

## References

- FastAPI: https://fastapi.tiangolo.com/
- Next.js: https://nextjs.org/docs
- InsightFace (ArcFace): https://github.com/deepinsight/insightface
- VINAI TTS: https://huggingface.co/vinai/vinai-tts
- Qdrant: https://qdrant.tech/documentation/
- Core ML: https://developer.apple.com/documentation/coreml
