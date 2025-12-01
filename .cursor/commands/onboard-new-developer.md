# Onboard New Developer (Face Recognition System)

## Overview
Onboarding guide for the Face Recognition System project (FastAPI, Next.js, Face Recognition, TTS, Vector DB, Mac M4 Pro optimization).

## Phase 1: Environment Setup (Day 1)

### 1. Access & Permissions
   - [ ] Repository access granted
   - [ ] CI access (if used)
   - [ ] Mac Mini M4 Pro access (for testing)
   - [ ] Database access (PostgreSQL, Qdrant)

### 2. Local Development Setup
   ```bash
   # Clone repository
   git clone <repository-url>
   cd /Users/autoeyes/Project/autoeyes/checkin

   # Backend: Python venv
   cd backend
   python3 -m venv venv
   source venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt

   # Frontend: Node.js setup
   cd ../frontend
   npm install

   # Verify MPS (Metal Performance Shaders) for Mac M4 Pro
   python - <<'PY'
import torch
print('MPS available:', torch.backends.mps.is_available())
PY
   ```

### 3. IDE Setup
   - [ ] Cursor / VS Code with Python extension
   - [ ] Select `venv` interpreter
   - [ ] Recommended: GitLens, YAML, Markdown All in One

### 4. Configuration
   ```bash
   # Setup environment variables
   cp backend/.env.example backend/.env
   cp frontend/.env.example frontend/.env.local

   # Start Docker containers (PostgreSQL, Qdrant)
   docker-compose up -d

   # Verify MPS and dependencies
   python -c "import torch; print('MPS:', torch.backends.mps.is_available())"
   python -c "from transformers import pipeline; print('Transformers OK')"
   ```

### 5. Initial Verification
   ```bash
   # Test backend
   cd backend
   uvicorn app.main:app --reload --port 8000
   # Visit http://localhost:8000/docs

   # Test frontend
   cd ../frontend
   npm run dev
   # Visit http://localhost:3000
   ```

## Phase 2: Understand the Project (Days 2-3)

### 1. Read Documentation
   - [ ] `docs/Phân tích Nghiệp vụ Hệ thống Nhận diện Khuôn mặt.md` (BRD)
   - [ ] `docs/implementation_plan.md` (Implementation Plan)
   - [ ] `standard/` (Development Standards)

### 2. Architecture Overview
   - [ ] Enrollment Flow: PWA → Camera → 5 Poses → Backend → Vector DB
   - [ ] Recognition Flow: Camera → Detection → Liveness → Recognition → TTS → Web UI
   - [ ] Async strategy: FastAPI async routes, Next.js server components
   - [ ] Config-driven parameters (`backend/app/config.py`)

### 3. Key Technologies
   - [ ] Python 3.10+ (Backend)
   - [ ] TypeScript + Next.js 14+ (Frontend)
   - [ ] FastAPI (Backend Framework)
   - [ ] PyTorch + MPS (Mac M4 Pro optimization)
   - [ ] VINAI TTS (vinai/vinai-tts) - Vietnamese TTS
   - [ ] ArcFace (InsightFace) - Face Recognition
   - [ ] RetinaFace/YOLOv8-Face - Face Detection
   - [ ] Qdrant - Vector Database
   - [ ] PostgreSQL - Metadata Database
   - [ ] Core ML - Neural Engine optimization

### 4. Run Sample Code
   ```bash
   # Start backend
   cd backend
   uvicorn app.main:app --reload

   # Start frontend
   cd ../frontend
   npm run dev

   # Test TTS endpoint
   curl -X POST http://localhost:8000/api/tts/generate \
     -H "Content-Type: application/json" \
     -d '{"text": "Xin chào", "language": "vi"}'
   ```

## Phase 3: Development Workflow (Days 4-5)

### 1. Git Workflow
   ```bash
   git checkout -b feature/<short-description>
   git add -p
   git commit -m "feat: <concise change>"
   git push -u origin HEAD
   ```

### 2. Code Quality Workflow
   ```bash
   # Backend: Style / lint
   cd backend
   ruff check . || true
   black . || true
   mypy . || true
   pytest -q

   # Frontend: Lint / type check
   cd ../frontend
   npm run lint
   npm run type-check
   npm run test
   ```

### 3. Cursor Command Cheatsheet
   - `setup-new-feature`
   - `code-review-checklist`
   - `create-pr`
   - `light-review-existing-diffs`

### 4. First Contribution
   - [ ] Pick a small module (e.g., TTS service, face detection utility)
   - [ ] Add tests (unit tests for services, integration tests for APIs)
   - [ ] Open PR with test results and sample outputs

## Phase 4: Deep Dive (Week 2)

### 1. Codebase Exploration
   ```bash
   # Backend structure
   ls -R backend/app
   rg "def .*detect|recognize|liveness|tts" backend/app || true

   # Frontend structure
   ls -R frontend/app
   ls -R frontend/components
   ```

### 2. Testing & Benchmarking
   - [ ] Unit tests for services (face detection, recognition, TTS)
   - [ ] Integration tests for API endpoints
   - [ ] E2E tests for enrollment and recognition flows
   - [ ] Record recognition latency, TTS RTF, memory usage

### 3. Common Tasks
   ```bash
   # Run tests and fix
   pytest -q
   ```

## Essential Commands Reference

### Daily Development
```bash
# Backend
cd backend
black . && ruff check . || true
pytest -q

# Frontend
cd frontend
npm run lint
npm run type-check
```

### Before Submission
```bash
# Backend
cd backend
pytest -q --maxfail=1
black . && ruff check . || true

# Frontend
cd frontend
npm run lint
npm run type-check
npm run test
``` 

## Common Issues and Solutions

### Issue: MPS not available
```bash
python -c "import torch; print(torch.backends.mps.is_available())"
# Ensure macOS 12.0+ and PyTorch 1.12+
```

### Issue: TTS model loading slow
```bash
# First load is slow, subsequent loads use cache
# Consider lazy loading and model caching
```

### Issue: Docker containers not starting
```bash
docker-compose up -d
docker-compose logs postgres qdrant
```

### Issue: Frontend build errors
```bash
cd frontend
rm -rf node_modules .next
npm install
npm run build
```

## Resources

- FastAPI: https://fastapi.tiangolo.com/
- Next.js: https://nextjs.org/docs
- InsightFace: https://github.com/deepinsight/insightface
- VINAI TTS: https://huggingface.co/vinai/vinai-tts
- Qdrant: https://qdrant.tech/documentation/
- Core ML: https://developer.apple.com/documentation/coreml
- PyTorch MPS: https://pytorch.org/docs/stable/notes/mps.html
