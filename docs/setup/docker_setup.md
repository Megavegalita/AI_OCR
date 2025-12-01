# Docker Setup Guide

## Overview

Hướng dẫn setup và sử dụng Docker cho dự án AI OCR.

## Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- Ít nhất 8GB RAM (khuyến nghị 16GB+)
- 50GB+ disk space (cho Ollama models)

## Services

### PostgreSQL Database
- **Port:** 5432
- **Database:** ai_ocr
- **User:** postgres
- **Password:** postgres (đổi trong production)

### Redis
- **Port:** 6379
- **Database:** 0
- **Purpose:** Message queue và caching

### MinIO Object Storage
- **API Port:** 9000
- **Console Port:** 9001
- **Access Key:** minioadmin
- **Secret Key:** minio_password (đổi trong production)
- **Purpose:** Lưu trữ invoice images

### Ollama LLM Service
- **Port:** 11434
- **Model:** qwen2.5:7b-instruct (cần pull sau khi start)
- **Purpose:** Information extraction từ OCR text

## Quick Start

### 1. Start All Services

```bash
docker-compose up -d
```

### 2. Check Service Status

```bash
docker-compose ps
```

### 3. View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f db
docker-compose logs -f redis
docker-compose logs -f minio
docker-compose logs -f ollama
```

### 4. Stop Services

```bash
docker-compose down
```

### 5. Stop and Remove Volumes

```bash
docker-compose down -v
```

## Service-Specific Setup

### PostgreSQL

#### Access Database

```bash
docker-compose exec db psql -U postgres -d ai_ocr
```

#### Run Migrations

Migrations tự động chạy khi container start lần đầu (từ `backend/migrations/`).

#### Manual Migration

```bash
docker-compose exec db psql -U postgres -d ai_ocr -f /docker-entrypoint-initdb.d/001_init_schema.sql
```

#### Backup Database

```bash
docker-compose exec db pg_dump -U postgres ai_ocr > backup.sql
```

#### Restore Database

```bash
docker-compose exec -T db psql -U postgres -d ai_ocr < backup.sql
```

### Redis

#### Access Redis CLI

```bash
docker-compose exec redis redis-cli
```

#### Check Queue Length

```bash
docker-compose exec redis redis-cli LLEN ocr_tasks
```

#### Monitor Queue

```bash
docker-compose exec redis redis-cli MONITOR
```

### MinIO

#### Access MinIO Console

1. Open browser: http://localhost:9001
2. Login với:
   - Username: minioadmin
   - Password: minio_password

#### Create Bucket (via CLI)

```bash
docker-compose exec minio mc alias set local http://localhost:9000 minioadmin minio_password
docker-compose exec minio mc mb local/invoices
```

#### List Files

```bash
docker-compose exec minio mc ls local/invoices
```

### Ollama

#### Pull Model

```bash
docker-compose exec ollama ollama pull qwen2.5:7b-instruct
```

#### List Models

```bash
docker-compose exec ollama ollama list
```

#### Test Model

```bash
docker-compose exec ollama ollama run qwen2.5:7b-instruct "Xin chào"
```

#### Check API

```bash
curl http://localhost:11434/api/tags
```

## Health Checks

Tất cả services có health checks. Kiểm tra status:

```bash
docker-compose ps
```

Services sẽ hiển thị `healthy` khi ready.

## Troubleshooting

### Port Already in Use

```bash
# Find process using port
lsof -i :5432
lsof -i :6379
lsof -i :9000
lsof -i :11434

# Kill process
kill -9 <PID>
```

### Service Won't Start

```bash
# Check logs
docker-compose logs <service-name>

# Restart service
docker-compose restart <service-name>

# Rebuild service
docker-compose build <service-name>
docker-compose up -d <service-name>
```

### Database Connection Error

```bash
# Check database is running
docker-compose ps db

# Check connection
docker-compose exec db pg_isready -U postgres
```

### Ollama Model Not Found

```bash
# Pull model
docker-compose exec ollama ollama pull qwen2.5:7b-instruct

# Verify
docker-compose exec ollama ollama list
```

## Production Considerations

1. **Change Default Passwords:** Update trong `.env` file
2. **Use Secrets:** Không hardcode passwords trong docker-compose.yml
3. **Enable SSL:** Configure SSL cho MinIO và PostgreSQL
4. **Backup Strategy:** Setup automated backups
5. **Resource Limits:** Set appropriate memory và CPU limits
6. **Network Security:** Chỉ expose necessary ports

## References

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [PostgreSQL Docker](https://hub.docker.com/_/postgres)
- [Redis Docker](https://hub.docker.com/_/redis)
- [MinIO Docker](https://hub.docker.com/r/minio/minio)
- [Ollama Docker](https://hub.docker.com/r/ollama/ollama)

