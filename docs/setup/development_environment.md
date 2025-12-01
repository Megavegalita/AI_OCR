# Development Environment Setup Guide

## Overview

Hướng dẫn setup môi trường phát triển cho dự án AI OCR.

## Prerequisites

- Python 3.10+
- Node.js 18+
- Docker & Docker Compose
- Git

## Backend Setup

### 1. Create Virtual Environment

```bash
cd backend
python -m venv venv

# Activate (macOS/Linux)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

### 2. Install Dependencies

```bash
# Production dependencies
pip install -r requirements.txt

# Development dependencies
pip install -r requirements-dev.txt
```

### 3. Setup Pre-commit Hooks

```bash
pre-commit install
```

### 4. Verify Installation

```bash
# Check Python version
python --version

# Check installed packages
pip list

# Run type checking
mypy --version
ruff --version
black --version
```

## Frontend Setup

### PWA Setup

```bash
cd frontend/pwa
npm install
npm run dev
```

### Admin Dashboard Setup

```bash
cd frontend/admin
npm install
npm run dev
```

## Docker Services

### Start All Services

```bash
docker-compose up -d
```

### Verify Services

```bash
# Check status
docker-compose ps

# Check logs
docker-compose logs -f
```

## Environment Configuration

### 1. Copy Environment Template

```bash
cp .env.example .env
```

### 2. Update Configuration

Edit `.env` với các giá trị phù hợp cho môi trường của bạn.

### 3. Load Environment Variables

```bash
# Backend
source .env  # hoặc sử dụng python-dotenv

# Frontend
# Variables với prefix NEXT_PUBLIC_ sẽ được expose
```

## Code Quality Tools

### Python

```bash
# Format code
black .

# Lint
ruff check .
ruff check . --fix

# Type check
mypy .
```

### TypeScript

```bash
# Lint
npm run lint

# Type check
npm run type-check
```

## Testing

### Backend Tests

```bash
cd backend
pytest -v
pytest --cov=app --cov-report=html
```

### Frontend Tests

```bash
cd frontend/pwa
npm test

cd ../admin
npm test
```

## IDE Configuration

### VS Code

Recommended extensions:
- Python
- Pylance
- Black Formatter
- ESLint
- Prettier

### PyCharm

- Enable Black formatter
- Configure Ruff as external tool
- Setup mypy type checking

## Common Issues

### Python Version

```bash
# Check version
python --version

# Should be 3.10+
# If not, install Python 3.10+
```

### Port Conflicts

```bash
# Check ports
lsof -i :8000  # API
lsof -i :5432  # PostgreSQL
lsof -i :6379  # Redis
lsof -i :9000  # MinIO
lsof -i :11434 # Ollama
```

### Docker Issues

```bash
# Restart Docker
docker-compose down
docker-compose up -d

# Rebuild containers
docker-compose build
docker-compose up -d
```

## Next Steps

1. Start Docker services
2. Pull Ollama model
3. Run database migrations
4. Start development servers
5. Begin Phase 2 development

## References

- [Python Virtual Environments](https://docs.python.org/3/tutorial/venv.html)
- [Node.js Documentation](https://nodejs.org/docs/)
- [Docker Documentation](https://docs.docker.com/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)

