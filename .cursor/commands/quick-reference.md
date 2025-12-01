# Quick Reference - AI OCR Commands

## Overview
Quick reference cho các commands thường dùng trong dự án AI OCR.

## Docker Commands

### Start Services
```bash
# Start all services
docker-compose up -d

# Start specific service
docker-compose up -d api
docker-compose up -d worker-ocr
docker-compose up -d ollama
```

### Stop Services
```bash
# Stop all services
docker-compose down

# Stop specific service
docker-compose stop api
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
docker-compose logs -f worker-ocr
docker-compose logs -f ollama
```

### Rebuild Services
```bash
# Rebuild specific service
docker-compose build api
docker-compose up -d api

# Rebuild all
docker-compose build
docker-compose up -d
```

## Database Commands

### PostgreSQL
```bash
# Connect to database
docker-compose exec db psql -U postgres -d ai_ocr

# Run SQL file
docker-compose exec -T db psql -U postgres -d ai_ocr < migrations/001_init.sql

# Backup database
docker-compose exec db pg_dump -U postgres ai_ocr > backup.sql

# Restore database
docker-compose exec -T db psql -U postgres -d ai_ocr < backup.sql
```

### Redis
```bash
# Connect to Redis CLI
docker-compose exec redis redis-cli

# Check queue length
docker-compose exec redis redis-cli LLEN ocr_tasks

# Clear queue
docker-compose exec redis redis-cli DEL ocr_tasks

# Monitor queue
docker-compose exec redis redis-cli MONITOR
```

### MinIO
```bash
# Access MinIO console
# http://localhost:9001
# User: minioadmin / Password: minio_password

# List buckets
docker-compose exec minio mc ls local

# List files in bucket
docker-compose exec minio mc ls local/invoices

# Copy file
docker-compose exec minio mc cp local/invoices/file.jpg /tmp/
```

## Ollama Commands

### Model Management
```bash
# List models
docker-compose exec ollama ollama list

# Pull model
docker-compose exec ollama ollama pull qwen2.5:7b-instruct
docker-compose exec ollama ollama pull llama3.1:8b-instruct

# Remove model
docker-compose exec ollama ollama rm qwen2.5:7b-instruct

# Test model
docker-compose exec ollama ollama run qwen2.5:7b-instruct "Xin chào"
```

### API Testing
```bash
# Check Ollama API
curl http://localhost:11434/api/tags

# Test generation
curl http://localhost:11434/api/generate -d '{
  "model": "qwen2.5:7b-instruct",
  "prompt": "Hello"
}'
```

## Backend Commands

### Development Server
```bash
cd backend

# Run API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run with specific workers
uvicorn app.main:app --workers 4 --host 0.0.0.0 --port 8000
```

### Celery Workers
```bash
cd backend

# Run OCR worker
celery -A app.worker worker --loglevel=info --concurrency=2 -Q ocr_tasks

# Run AI extraction worker
celery -A app.worker worker --loglevel=info --concurrency=2 -Q ai_extraction

# Run all workers
celery -A app.worker worker --loglevel=info --concurrency=4

# Run beat (scheduled tasks)
celery -A app.worker beat --loglevel=info
```

### Code Quality
```bash
cd backend

# Format code
black .

# Lint
ruff check .
ruff check . --fix

# Type check
mypy .

# All checks
black . && ruff check . && mypy .
```

### Testing
```bash
cd backend

# Run all tests
pytest -v

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test
pytest tests/services/test_ocr_service.py -v

# Run integration tests
pytest -k integration -v
```

## Frontend Commands

### PWA Development
```bash
cd frontend/pwa

# Install dependencies
npm install

# Run dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint
npm run lint

# Type check
npm run type-check
```

### Admin Dashboard
```bash
cd frontend/admin

# Install dependencies
npm install

# Run dev server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Lint
npm run lint

# Type check
npm run type-check
```

## API Testing

### Health Checks
```bash
# API health
curl http://localhost:8000/api/v1/system/health

# Hardware status
curl http://localhost:8000/api/v1/system/hardware

# Database status
curl http://localhost:8000/api/v1/system/database
```

### Invoice Endpoints
```bash
# Upload invoice
curl -X POST http://localhost:8000/api/v1/invoices/upload \
  -H "Authorization: Bearer <token>" \
  -F "file=@invoice.jpg"

# Get invoice
curl http://localhost:8000/api/v1/invoices/{invoice_id}

# List invoices
curl http://localhost:8000/api/v1/invoices?status=PENDING

# Update invoice
curl -X PUT http://localhost:8000/api/v1/invoices/{invoice_id} \
  -H "Content-Type: application/json" \
  -d '{"status": "APPROVED"}'

# Approve invoice
curl -X POST http://localhost:8000/api/v1/invoices/{invoice_id}/approve

# Export invoice
curl http://localhost:8000/api/v1/invoices/{invoice_id}/export?format=json
```

## Hardware Detection

### Check Hardware
```bash
# Check NVIDIA GPU
nvidia-smi

# Check CUDA
python -c "import torch; print(torch.cuda.is_available())"

# Check Apple Neural Engine (MPS)
python -c "import torch; print(torch.backends.mps.is_available())"

# Check CPU info
python -c "import psutil; print(psutil.cpu_count())"
```

### Test Hardware Performance
```bash
cd backend

# Test OCR on GPU
pytest tests/hardware/test_gpu.py -v

# Test OCR on Neural Engine
pytest tests/hardware/test_neural_engine.py -v

# Test OCR on CPU
pytest tests/hardware/test_cpu.py -v
```

## Git Commands

### Branch Management
```bash
# Create feature branch
git checkout -b feature/<feature-name>

# Create phase branch
git checkout -b phase/<phase-number>-<phase-name>

# Switch branch
git checkout main

# List branches
git branch -a
```

### Commit & Push
```bash
# Stage changes
git add .

# Commit
git commit -m "feat: add OCR service"

# Push
git push origin feature/<feature-name>

# Push with tracking
git push -u origin feature/<feature-name>
```

## Monitoring

### Check Service Status
```bash
# Docker services
docker-compose ps

# API server
curl http://localhost:8000/api/v1/system/health

# Database
docker-compose exec db pg_isready

# Redis
docker-compose exec redis redis-cli ping

# Ollama
curl http://localhost:11434/api/tags
```

### Resource Usage
```bash
# Docker stats
docker stats

# Specific container
docker stats api worker-ocr ollama

# Disk usage
docker system df

# Clean up
docker system prune
```

## Troubleshooting

### Common Issues

#### Port Already in Use
```bash
# Find process using port
lsof -i :8000
lsof -i :11434

# Kill process
kill -9 <PID>
```

#### Database Connection Error
```bash
# Check database status
docker-compose exec db pg_isready

# Check connection string
cat database/database.json

# Test connection
docker-compose exec db psql -U postgres -d ai_ocr -c "SELECT 1;"
```

#### Redis Connection Error
```bash
# Check Redis status
docker-compose exec redis redis-cli ping

# Check Redis config
docker-compose exec redis redis-cli CONFIG GET "*"
```

#### Ollama Model Not Found
```bash
# List models
docker-compose exec ollama ollama list

# Pull model
docker-compose exec ollama ollama pull qwen2.5:7b-instruct
```

## References

- **BRA:** `docs/BRA.md`
- **SA:** `docs/SA.md`
- **Ollama Integration:** `docs/ollama_integration.md`
- **Database Config:** `database/database.json`
- **Setup Feature:** `.cursor/commands/setup-ocr-feature.md`
- **Test System:** `.cursor/commands/test-ocr-system.md`

