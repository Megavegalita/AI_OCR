# AI OCR - Hệ thống Tự động hóa Xử lý Hóa đơn Việt Nam

Hệ thống AI OCR chuyên dụng cho việc nhận dạng và trích xuất thông tin từ hóa đơn Việt Nam sử dụng công nghệ Open Source.

## 🎯 Mục tiêu

- **Tự động hóa:** Giảm 90% thời gian nhập liệu thủ công
- **Độ chính xác:** OCR >95%, Information Extraction >90%
- **Hiệu năng:** Xử lý <10s/hóa đơn (GPU), <30s/hóa đơn (CPU)
- **Khả năng mở rộng:** 1000+ hóa đơn/ngày
- **Đa nền tảng:** Hỗ trợ GPU, Neural Engine, CPU

## 🏗️ Kiến trúc

Hệ thống được xây dựng với kiến trúc Microservices:

- **Frontend:** React PWA (Mobile) + Next.js Admin Dashboard
- **Backend:** FastAPI với Celery workers
- **OCR Engine:** PaddleOCR (PP-OCRv4)
- **LLM Service:** Ollama (Qwen2.5/Llama 3.1)
- **Database:** PostgreSQL + Redis + MinIO

## 📚 Tài liệu

- **[BRA](./docs/BRA.md)** - Business Requirements Analysis
- **[SA](./docs/SA.md)** - Solution Architecture
- **[Implementation Plan](./docs/planning/implementation_plan.md)** - Master Implementation Plan
- **[Ollama Integration](./docs/ollama_integration.md)** - Ollama Setup Guide
- **[Development Standards](./standard/)** - Coding Standards và Guidelines

## 🚀 Quick Start

### Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- Python 3.10+
- Node.js 18+
- Git

### Setup Development Environment

```bash
# Clone repository
git clone <repository-url>
cd AI_OCR

# Start all services
docker-compose up -d

# Setup Python environment
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Setup Frontend (PWA)
cd ../frontend/pwa
npm install

# Setup Frontend (Admin)
cd ../admin
npm install
```

### Run Services

```bash
# Start all Docker services
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f
```

### Pull Ollama Model

```bash
# Pull Qwen2.5-7B-Instruct model
docker-compose exec ollama ollama pull qwen2.5:7b-instruct

# Verify model
docker-compose exec ollama ollama list
```

## 📁 Cấu trúc Dự án

```
AI_OCR/
├── backend/              # FastAPI Backend
├── frontend/            # React PWA + Next.js Admin
├── docs/                # Documentation
│   ├── BRA.md          # Business Requirements
│   ├── SA.md           # Solution Architecture
│   └── planning/       # Phase plans
├── database/           # Database configuration
├── standard/           # Development standards
├── .cursor/           # Cursor IDE commands
├── docker-compose.yml # Docker services
└── README.md          # This file
```

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest -v

# Frontend tests
cd frontend/pwa
npm test

cd ../admin
npm test
```

## 📝 Development Workflow

1. **Start Phase:** Xem `.cursor/commands/start_new_phase.md`
2. **Setup Feature:** Xem `.cursor/commands/setup-ocr-feature.md`
3. **Test System:** Xem `.cursor/commands/test-ocr-system.md`
4. **Cleanup Phase:** Xem `.cursor/commands/cleanup-phase.md`

## 🔧 Configuration

- **Database Config:** [`database/database.json`](./database/database.json)
- **Environment Variables:** Copy `.env.example` to `.env`

## 📊 Current Status

- **Phase 1:** 🔄 Setup & Infrastructure (In Progress)
- **Phase 2:** ⏳ Backend Core Services (Pending)
- **Phase 3:** ⏳ Celery Workers & Task Queue (Pending)
- **Phase 4:** ⏳ PWA Frontend (Pending)
- **Phase 5:** ⏳ Admin Dashboard (Pending)
- **Phase 6:** ⏳ Hardware Optimization (Pending)
- **Phase 7:** ⏳ Integration & Testing (Pending)
- **Phase 8:** ⏳ Deployment & Monitoring (Pending)

## 🤝 Contributing

Xem [Development Standards](./standard/README.md) và [Coding Guidelines](./standard/coding_guidelines.md) trước khi contribute.

## 📄 License

[License information]

## 👥 Team

Development Team

---

**Last Updated:** 2025-01-XX

