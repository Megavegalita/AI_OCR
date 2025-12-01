# Solution Architecture (SA)
## Hệ thống Tự động hóa Xử lý Hóa đơn Việt Nam với AI OCR

**Version:** 1.0  
**Date:** 2025-01-XX  
**Status:** Draft  
**Author:** Development Team

---

## 1. Executive Summary

Tài liệu này mô tả kiến trúc giải pháp cho hệ thống AI OCR xử lý hóa đơn Việt Nam. Kiến trúc được thiết kế theo mô hình Microservices (dạng đơn giản hóa) kết hợp Event-Driven, đảm bảo tính tách biệt giữa các thành phần để dễ dàng bảo trì và mở rộng.

### 1.1. Kiến trúc Tổng quan

```
┌─────────────────────────────────────────────────────────────┐
│                        Client Layer                          │
│  ┌──────────────┐              ┌──────────────┐             │
│  │   PWA App    │              │   Dashboard  │             │
│  │  (Mobile)    │              │   (Admin)    │             │
│  └──────┬───────┘              └──────┬───────┘             │
└─────────┼─────────────────────────────┼─────────────────────┘
          │ HTTPS                       │ HTTPS
          ▼                             ▼
┌─────────────────────────────────────────────────────────────┐
│                      API Gateway Layer                      │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              FastAPI Application                      │  │
│  │  - Authentication & Authorization                     │  │
│  │  - Request Validation                                │  │
│  │  - Rate Limiting                                     │  │
│  └──────┬───────────────────────────────┬────────────────┘  │
└─────────┼───────────────────────────────┼───────────────────┘
          │                               │
          ▼                               ▼
┌─────────────────────────┐   ┌──────────────────────────┐
│   Object Storage        │   │    Relational Database    │
│   (MinIO)              │   │    (PostgreSQL)          │
└─────────────────────────┘   └──────────────────────────┘
          │                               │
          │                               │
┌─────────┼───────────────────────────────┼───────────────────┐
│         │                               │                    │
│         ▼                               ▼                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │            Message Queue (Redis)                      │   │
│  └───────────────────┬──────────────────────────────────┘   │
│                      │                                        │
│                      ▼                                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         Background Workers (Celery)                   │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌────────────┐ │   │
│  │  │ OCR Worker   │  │  AI Worker   │  │ LLM Worker │ │   │
│  │  │(PaddleOCR)   │  │ (Extraction) │  │  (Ollama)  │ │   │
│  │  └──────┬───────┘  └──────┬───────┘  └─────┬──────┘ │   │
│  └─────────┼─────────────────┼─────────────────┼────────┘   │
│            │                 │                 │            │
│            ▼                 ▼                 ▼            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         AI/ML Services Layer                          │   │
│  │  ┌──────────────┐              ┌──────────────┐     │   │
│  │  │  PaddleOCR   │              │   Ollama     │     │   │
│  │  │   Service    │              │   Service    │     │   │
│  │  └──────────────┘              └──────────────┘     │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         Hardware Abstraction Layer                    │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐         │   │
│  │  │ NVIDIA   │  │  M4 Pro  │  │   CPU    │         │   │
│  │  │   GPU    │  │  Neural  │  │  Fallback │         │   │
│  │  │ (CUDA)   │  │  Engine  │  │           │         │   │
│  │  └──────────┘  └──────────┘  └──────────┘         │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

---

## 2. Architecture Principles

### 2.1. Design Principles

1. **Separation of Concerns:** Mỗi service có trách nhiệm rõ ràng
2. **Scalability:** Hỗ trợ horizontal scaling
3. **Resilience:** Graceful degradation khi component fail
4. **Performance:** Tối ưu cho latency và throughput
5. **Security:** Defense in depth
6. **Maintainability:** Code dễ đọc, dễ test, dễ maintain

### 2.2. Architectural Patterns

- **Microservices:** Tách biệt các service độc lập
- **Event-Driven:** Sử dụng message queue cho async processing
- **API Gateway:** Single entry point cho tất cả requests
- **CQRS:** Tách biệt read và write operations (nếu cần)
- **Repository Pattern:** Abstraction layer cho database access

---

## 3. Component Architecture

### 3.1. Frontend Layer

#### 3.1.1. PWA Application (Mobile)

**Technology Stack:**
- React.js với Vite
- TypeScript
- PWA Plugin (vite-plugin-pwa)
- jscanify (Document scanning)
- OpenCV.js (Image processing)

**Responsibilities:**
- Capture invoice images via camera
- Client-side image preprocessing
- Upload to backend API
- Offline support với Service Worker
- Real-time feedback

**Key Features:**
- Auto document detection
- Perspective correction
- Image enhancement
- Offline queue

#### 3.1.2. Admin Dashboard

**Technology Stack:**
- Next.js (App Router)
- React Admin Framework (Refine)
- Shadcn UI components
- Tailwind CSS

**Responsibilities:**
- Invoice review and verification
- Search and filter invoices
- Manual correction
- Export data (Excel, CSV, JSON)
- User management
- System monitoring

**Key Features:**
- Side-by-side view (Image + Form)
- Confidence highlighting
- Keyboard shortcuts
- Batch operations

### 3.2. API Gateway Layer

#### 3.2.1. FastAPI Application

**Technology Stack:**
- FastAPI (Python 3.10+)
- Pydantic v2 (Validation)
- JWT Authentication
- Rate Limiting
- CORS Middleware

**Responsibilities:**
- Request routing
- Authentication & Authorization
- Input validation
- Rate limiting
- Error handling
- API documentation (Swagger)

**Key Endpoints:**
```
POST   /api/v1/invoices/upload          # Upload invoice image
GET    /api/v1/invoices/{id}             # Get invoice details
GET    /api/v1/invoices                  # List invoices (with filters)
PUT    /api/v1/invoices/{id}             # Update invoice
POST   /api/v1/invoices/{id}/approve     # Approve invoice
GET    /api/v1/invoices/{id}/export     # Export invoice data
GET    /api/v1/system/health            # Health check
GET    /api/v1/system/hardware          # Hardware status
```

### 3.3. Processing Layer

#### 3.3.1. Message Queue (Redis)

**Configuration:**
- Redis configuration: [`database/database.json`](../../database/database.json)
- Default connection: Redis 7 on port 6379
- Database index: 4 (development)

**Responsibilities:**
- Task queue management
- Task distribution
- Result storage
- Pub/Sub for real-time updates

**Queue Structure:**
```
ocr_tasks          # OCR processing queue
ai_extraction      # AI extraction queue
notification       # Notification queue
```

#### 3.3.2. Background Workers (Celery)

**Technology Stack:**
- Celery (Task queue)
- Redis (Broker & Result Backend)
- PaddleOCR (OCR Engine)
- Ollama Client (LLM)

**Worker Types:**

1. **OCR Worker**
   - Process images với PaddleOCR
   - Text detection và recognition
   - Table extraction (PP-Structure)
   - Output: Raw text với bounding boxes

2. **AI Extraction Worker**
   - Receive OCR text
   - Call Ollama LLM for extraction
   - Data normalization
   - Validation
   - Output: Structured JSON

3. **Notification Worker**
   - Send notifications (email, webhook)
   - Update status
   - Trigger workflows

### 3.4. AI/ML Services Layer

#### 3.4.1. PaddleOCR Service

**Configuration:**
```python
# OCR Configuration
OCR_CONFIG = {
    "use_angle_cls": True,
    "lang": "vi",
    "det_model_dir": "models/det",
    "rec_model_dir": "models/rec/vietnamese_server_v2.0",
    "det_limit_side_len": 1960,  # For high-res invoices
    "use_gpu": True,  # Auto-detect
    "gpu_mem": 500,   # MB
}
```

**Processing Pipeline:**
1. Text Detection (DBNet)
2. Orientation Classification
3. Text Recognition (SVTR)
4. Table Structure Analysis (PP-Structure)

#### 3.4.2. Ollama LLM Service

**Configuration:**
```python
# LLM Configuration
LLM_CONFIG = {
    "host": "http://ollama:11434",
    "model": "qwen2.5:7b-instruct",
    "temperature": 0.1,
    "max_tokens": 2048,
    "timeout": 300,
}
```

**Prompt Engineering:**
- System prompt với JSON schema
- Few-shot examples
- Chain-of-thought reasoning
- Output validation

### 3.5. Data Layer

#### 3.5.1. PostgreSQL Database

**Configuration:**
- Database configuration file: [`database/database.json`](../../database/database.json)
- Default connection: PostgreSQL 15 on port 5432
- Database name: `ai_ocr` (development) / `invoice_app` (production)

**Schema Design:**

```sql
-- Invoices table
CREATE TABLE invoices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_serial VARCHAR(50),
    invoice_number VARCHAR(50),
    date DATE,
    seller_name VARCHAR(255),
    seller_tax_id VARCHAR(20),
    seller_address TEXT,
    buyer_name VARCHAR(255),
    buyer_tax_id VARCHAR(20),
    total_amount_pre_tax BIGINT,
    tax_rate DECIMAL(5,2),
    tax_amount BIGINT,
    total_amount BIGINT,
    status VARCHAR(20) DEFAULT 'PENDING',
    confidence_score DECIMAL(3,2),
    ocr_text TEXT,
    extracted_data JSONB,
    image_url TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    created_by UUID,
    approved_by UUID,
    approved_at TIMESTAMP
);

-- Line items table
CREATE TABLE invoice_line_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_id UUID REFERENCES invoices(id) ON DELETE CASCADE,
    name VARCHAR(255),
    unit VARCHAR(50),
    quantity DECIMAL(10,2),
    unit_price BIGINT,
    amount BIGINT,
    line_number INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Processing logs
CREATE TABLE processing_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_id UUID REFERENCES invoices(id),
    stage VARCHAR(50),
    status VARCHAR(20),
    message TEXT,
    error_details JSONB,
    processing_time_ms INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_invoices_status ON invoices(status);
CREATE INDEX idx_invoices_date ON invoices(date);
CREATE INDEX idx_invoices_seller_tax_id ON invoices(seller_tax_id);
CREATE INDEX idx_invoices_buyer_tax_id ON invoices(buyer_tax_id);
CREATE INDEX idx_invoices_created_at ON invoices(created_at);
CREATE INDEX idx_extracted_data ON invoices USING GIN(extracted_data);
```

#### 3.5.2. MinIO Object Storage

**Bucket Structure:**
```
invoices/
  ├── raw/              # Original uploaded images
  │   └── {year}/{month}/{invoice_id}.jpg
  ├── processed/        # Preprocessed images
  │   └── {year}/{month}/{invoice_id}_processed.jpg
  └── thumbnails/       # Thumbnails for dashboard
      └── {year}/{month}/{invoice_id}_thumb.jpg
```

**Access Control:**
- Private buckets
- Presigned URLs với expiration
- CORS configuration

### 3.6. Hardware Abstraction Layer

#### 3.6.1. Device Detection

```python
class HardwareDetector:
    """Detect and manage hardware resources."""
    
    def detect_devices(self) -> List[Device]:
        """Detect available hardware."""
        devices = []
        
        # Check NVIDIA GPU
        if self._check_nvidia_gpu():
            devices.append(Device(
                type="nvidia_gpu",
                name=self._get_gpu_name(),
                memory=self._get_gpu_memory(),
                available=True
            ))
        
        # Check Apple Neural Engine
        if self._check_apple_neural_engine():
            devices.append(Device(
                type="apple_neural_engine",
                name="Apple Neural Engine",
                available=True
            ))
        
        # CPU fallback
        devices.append(Device(
            type="cpu",
            name=self._get_cpu_name(),
            cores=self._get_cpu_cores(),
            available=True
        ))
        
        return devices
    
    def select_optimal_device(self) -> Device:
        """Select best available device."""
        devices = self.detect_devices()
        
        # Priority: GPU > Neural Engine > CPU
        for device_type in ["nvidia_gpu", "apple_neural_engine", "cpu"]:
            for device in devices:
                if device.type == device_type and device.available:
                    return device
        
        raise RuntimeError("No available device found")
```

#### 3.6.2. Device-Specific Configuration

**NVIDIA GPU:**
```python
# PaddleOCR GPU config
ocr_config = {
    "use_gpu": True,
    "gpu_mem": 500,
    "enable_mkldnn": False,
}

# Ollama GPU config
ollama_config = {
    "num_gpu": 1,
    "num_thread": 4,
}
```

**Apple M4 Pro:**
```python
# PaddleOCR MPS config
ocr_config = {
    "use_gpu": False,
    "use_mps": True,  # Metal Performance Shaders
}

# Ollama Metal config
ollama_config = {
    "device": "mps",
    "num_thread": 8,
}
```

**CPU Fallback:**
```python
# PaddleOCR CPU config
ocr_config = {
    "use_gpu": False,
    "enable_mkldnn": True,  # Intel MKL-DNN
    "cpu_threads": 8,
}

# Ollama CPU config (quantized model)
ollama_config = {
    "device": "cpu",
    "num_thread": 8,
    "model": "qwen2.5:7b-instruct-q4_0",  # Quantized
}
```

---

## 4. Data Flow

### 4.1. Invoice Upload Flow

```
1. User captures image (PWA)
   ↓
2. Client-side preprocessing (jscanify)
   ↓
3. Upload to FastAPI (/api/v1/invoices/upload)
   ↓
4. FastAPI validates and saves to MinIO
   ↓
5. Create invoice record in PostgreSQL (status: PENDING)
   ↓
6. Enqueue task to Redis (ocr_tasks queue)
   ↓
7. Return response to client (202 Accepted)
```

### 4.2. OCR Processing Flow

```
1. Celery Worker picks task from queue
   ↓
2. Download image from MinIO
   ↓
3. Run PaddleOCR:
   - Text Detection
   - Orientation Classification
   - Text Recognition
   - Table Structure Analysis
   ↓
4. Save OCR text to database
   ↓
5. Enqueue AI extraction task
   ↓
6. Update invoice status (PROCESSING)
```

### 4.3. AI Extraction Flow

```
1. Celery Worker picks AI extraction task
   ↓
2. Load OCR text from database
   ↓
3. Construct prompt with system instructions
   ↓
4. Call Ollama API:
   POST /api/generate
   {
     "model": "qwen2.5:7b-instruct",
     "prompt": "...",
     "system": "..."
   }
   ↓
5. Parse JSON response
   ↓
6. Validate and normalize data:
   - Date normalization
   - Number formatting
   - Tax ID validation
   - Math validation
   ↓
7. Save structured data to database
   ↓
8. Update invoice status:
   - COMPLETED (if confidence > 0.9)
   - REVIEW_NEEDED (if confidence < 0.9)
   ↓
9. Send notification (optional)
```

### 4.4. Review and Approval Flow

```
1. Accountant opens Dashboard
   ↓
2. Dashboard fetches invoices (status: REVIEW_NEEDED)
   ↓
3. Display side-by-side (Image + Form)
   ↓
4. Accountant reviews and corrects
   ↓
5. Submit approval:
   PUT /api/v1/invoices/{id}
   ↓
6. Update invoice status: APPROVED
   ↓
7. Trigger export/webhook (optional)
```

---

## 5. Infrastructure Design

### 5.1. Docker Architecture

```yaml
version: '3.8'

services:
  # Frontend
  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - api
    networks:
      - app_network

  # API Gateway
  api:
    build: ./backend
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/invoice_app
      - REDIS_URL=redis://redis:6379/0
      - MINIO_ENDPOINT=minio:9000
      - OLLAMA_HOST=http://ollama:11434
    depends_on:
      - db
      - redis
      - minio
      - ollama
    networks:
      - app_network

  # Workers
  worker-ocr:
    build: ./backend
    command: celery -A app.worker worker --loglevel=info --concurrency=2 -Q ocr_tasks
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/invoice_app
      - REDIS_URL=redis://redis:6379/0
      - MINIO_ENDPOINT=minio:9000
      - OLLAMA_HOST=http://ollama:11434
    deploy:
      resources:
        limits:
          memory: 8G
    depends_on:
      - db
      - redis
      - minio
    networks:
      - app_network

  worker-ai:
    build: ./backend
    command: celery -A app.worker worker --loglevel=info --concurrency=2 -Q ai_extraction
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/invoice_app
      - REDIS_URL=redis://redis:6379/0
      - OLLAMA_HOST=http://ollama:11434
    depends_on:
      - db
      - redis
      - ollama
    networks:
      - app_network

  # AI Services
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    environment:
      - OLLAMA_HOST=0.0.0.0
    # Uncomment for GPU
    # deploy:
    #   resources:
    #     reservations:
    #       devices:
    #         - driver: nvidia
    #           count: 1
    #           capabilities: [gpu]
    networks:
      - app_network

  # Database
  db:
    image: postgres:15-alpine
    environment:
      - POSTGRES_DB=invoice_app
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
    volumes:
      - pg_data:/var/lib/postgresql/data
    networks:
      - app_network

  # Cache & Queue
  redis:
    image: redis:7-alpine
    command: redis-server --save 60 1 --loglevel warning
    volumes:
      - redis_data:/data
    networks:
      - app_network

  # Object Storage
  minio:
    image: minio/minio
    command: server /data --console-address ":9001"
    environment:
      - MINIO_ROOT_USER=minioadmin
      - MINIO_ROOT_PASSWORD=minio_password
    volumes:
      - minio_data:/data
    ports:
      - "9000:9000"
      - "9001:9001"
    networks:
      - app_network

volumes:
  pg_data:
  redis_data:
  minio_data:
  ollama_data:

networks:
  app_network:
    driver: bridge
```

### 5.2. Scaling Strategy

**Horizontal Scaling:**
- Scale API workers: `docker-compose scale api=3`
- Scale OCR workers: `docker-compose scale worker-ocr=5`
- Scale AI workers: `docker-compose scale worker-ai=3`

**Vertical Scaling:**
- Increase worker memory limits
- Use more powerful GPU
- Increase database connection pool

**Load Balancing:**
- Use Nginx/HAProxy for API load balancing
- Redis queue tự động distribute tasks

### 5.3. Monitoring and Logging

**Metrics:**
- Request rate và latency
- Queue length
- Worker utilization
- GPU/CPU usage
- Error rate

**Logging:**
- Structured logging (JSON format)
- Centralized logging (ELK stack hoặc Loki)
- Log levels: DEBUG, INFO, WARNING, ERROR

**Health Checks:**
- API health endpoint
- Database connectivity check
- Redis connectivity check
- Ollama health check

---

## 6. Security Architecture

### 6.1. Authentication & Authorization

- **JWT-based Authentication:** Stateless, scalable
- **Role-Based Access Control (RBAC):**
  - Admin: Full access
  - Accountant: Read/Write invoices
  - Field User: Upload only

### 6.2. Data Security

- **Encryption in Transit:** TLS 1.2+
- **Encryption at Rest:** Database encryption, MinIO encryption
- **Presigned URLs:** Time-limited access to images
- **Input Validation:** Pydantic models
- **SQL Injection Prevention:** Parameterized queries

### 6.3. Network Security

- **Firewall Rules:** Only expose necessary ports
- **Internal Network:** Services communicate via Docker network
- **VPN Access:** For admin dashboard (optional)

---

## 7. Performance Optimization

### 7.1. Caching Strategy

- **Redis Cache:**
  - Frequently accessed invoices
  - User sessions
  - API responses

- **CDN:** For static assets (PWA)

### 7.2. Database Optimization

- **Indexes:** On frequently queried columns
- **Connection Pooling:** AsyncPG pool
- **Query Optimization:** Avoid N+1 queries
- **Partitioning:** Partition invoices table by date (if needed)

### 7.3. Image Processing Optimization

- **Client-side Preprocessing:** Reduce upload size
- **Image Compression:** JPEG quality optimization
- **Thumbnail Generation:** For dashboard display
- **Lazy Loading:** Load images on demand

---

## 8. Deployment Strategy

### 8.1. Development Environment

- Docker Compose với hot reload
- Local development với ngrok/tunnels
- Mock services cho testing

### 8.2. Staging Environment

- Production-like setup
- Test data
- Performance testing

### 8.3. Production Environment

- **Blue-Green Deployment:** Zero downtime
- **Rolling Updates:** Gradual rollout
- **Database Migrations:** Versioned migrations
- **Backup Strategy:** Daily backups

---

## 9. Disaster Recovery

### 9.1. Backup Strategy

- **Database:** Daily automated backups
- **Object Storage:** Replication to secondary storage
- **Configuration:** Version controlled in Git

### 9.2. Recovery Procedures

- **RTO (Recovery Time Objective):** < 4 hours
- **RPO (Recovery Point Objective):** < 24 hours
- **Failover:** Automated failover to standby

---

## 10. Future Enhancements

1. **Multi-tenant Support:** Support multiple organizations
2. **Advanced Analytics:** Invoice analytics dashboard
3. **Integration:** Direct integration with tax authority systems
4. **Mobile Apps:** Native iOS/Android apps
5. **AI Improvements:** Fine-tuned models for Vietnamese invoices
6. **Blockchain:** Invoice verification on blockchain

---

## 11. Appendix

### 11.1. Technology Stack Summary

| Layer | Technology |
|-------|-----------|
| Frontend PWA | React, Vite, TypeScript, jscanify |
| Frontend Dashboard | Next.js, Refine, Shadcn UI |
| Backend API | FastAPI, Python 3.10+ |
| Task Queue | Celery, Redis |
| OCR Engine | PaddleOCR (PP-OCRv4) |
| LLM Service | Ollama (Qwen2.5/Llama 3.1) |
| Database | PostgreSQL 15 |
| Object Storage | MinIO |
| Containerization | Docker, Docker Compose |
| Monitoring | Prometheus, Grafana (optional) |

### 11.2. Configuration Files

- **Database Configuration:** [`database/database.json`](../../database/database.json)
  - PostgreSQL connection settings
  - Redis connection settings
  - Qdrant vector database settings (if used)

### 11.3. References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [PaddleOCR Documentation](https://github.com/PaddlePaddle/PaddleOCR)
- [Ollama Documentation](https://ollama.ai/docs)
- [Celery Documentation](https://docs.celeryq.dev/)
- [Docker Documentation](https://docs.docker.com/)

---

**Document Control:**
- **Version History:**
  - v1.0 (2025-01-XX): Initial draft

**Approval:**
- [ ] Technical Lead
- [ ] Solution Architect
- [ ] DevOps Lead

