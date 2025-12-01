# Development Standards

Thư mục này chứa các tiêu chuẩn phát triển phần mềm cho dự án **Hệ thống AI OCR Hóa đơn Việt Nam**.

## Các File Tiêu chuẩn

### 1. `python_backend_standards.md`
Tiêu chuẩn phát triển cho Backend Python/FastAPI:
- Code style và PEP 8
- FastAPI best practices
- Pydantic models
- Service layer patterns
- Database patterns
- AI/ML model integration
- Testing standards
- Code documentation (module docstrings, service/database documentation)

### 2. `typescript_frontend_standards.md`
Tiêu chuẩn phát triển cho Frontend TypeScript/Next.js:
- TypeScript configuration
- React patterns (Server/Client Components)
- Next.js App Router best practices
- Component patterns
- State management
- Testing standards
- Documentation requirements (JSDoc, storybook/MDX usage examples)

### 3. `project_structure.md`
Cấu trúc dự án chuẩn:
- Root structure
- Backend structure
- Frontend structure
- File naming conventions
- Module organization
- Configuration management

### 4. `coding_guidelines.md`
Hướng dẫn coding chung:
- Clean Code principles
- Code documentation expectations
- Error handling
- Performance optimization
- Common patterns
- Code review checklist

## Tech Stack

### Backend
- Python 3.10+
- FastAPI
- Pydantic v2
- Celery (Task Queue)
- Redis (Message Broker)
- PaddleOCR (OCR Engine - PP-OCRv4)
- Ollama (LLM Service - Qwen2.5/Llama 3.1)
- PostgreSQL (Metadata DB)
- MinIO (Object Storage)

### Frontend
- TypeScript 5+
- React 18+ với Vite
- Next.js 14+ (App Router) - cho Admin Dashboard
- Tailwind CSS
- Shadcn UI / Refine (Admin Framework)
- jscanify (Document Scanning)
- OpenCV.js (Image Processing)
- PWA Support

### AI/ML Services
- PaddleOCR (Vietnamese OCR)
- Ollama (Local LLM)
- Hardware Support:
  - NVIDIA GPU (CUDA)
  - Apple M4 Pro Neural Engine (MPS)
  - CPU Fallback

## Quick Reference

### Backend Commands
```bash
cd backend
# Format code
black .
ruff check .

# Type check
mypy .

# Run tests
pytest -q

# Run API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run Celery worker
celery -A app.worker worker --loglevel=info --concurrency=2

# Run Celery beat (scheduled tasks)
celery -A app.worker beat --loglevel=info

# Check database connection
python -c "from app.db.metadata_db import MetadataDB; import asyncio; asyncio.run(MetadataDB().connect())"
```

### Frontend Commands
```bash
cd frontend
# Install dependencies
npm install

# Lint
npm run lint

# Type check
npm run type-check

# Run tests
npm run test

# Run dev server (PWA)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Docker Commands
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Rebuild specific service
docker-compose build api
docker-compose up -d api

# Check service status
docker-compose ps

# Access database
docker-compose exec db psql -U postgres -d ai_ocr

# Access Redis CLI
docker-compose exec redis redis-cli

# Pull Ollama model
docker-compose exec ollama ollama pull qwen2.5:7b-instruct
```

## Code Review

Xem checklist chi tiết tại: `.cursor/commands/code-review-checklist.md`

## Onboarding

Xem hướng dẫn onboarding tại: `.cursor/commands/onboard-new-developer.md`

## References

- **BRA (Business Requirements):** [`docs/BRA.md`](../docs/BRA.md)
- **SA (Solution Architecture):** [`docs/SA.md`](../docs/SA.md)
- **Ollama Integration:** [`docs/ollama_integration.md`](../docs/ollama_integration.md)
- **Database Config:** [`database/database.json`](../database/database.json)
- **Research Document:** [`docs/research/Giải pháp OCR Hóa Đơn Open Source.txt`](../docs/research/Giải pháp OCR Hóa Đơn Open Source.txt)

