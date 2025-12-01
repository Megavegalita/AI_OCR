# Ollama Setup Guide

## Overview

Hướng dẫn setup và sử dụng Ollama LLM service cho dự án AI OCR.

## Quick Start

### 1. Start Ollama Service

```bash
docker-compose up -d ollama
```

### 2. Wait for Service Ready

```bash
# Check health
docker-compose ps ollama

# Check logs
docker-compose logs -f ollama
```

### 3. Pull Model

```bash
# Pull Qwen2.5-7B-Instruct (recommended)
docker-compose exec ollama ollama pull qwen2.5:7b-instruct

# Or pull Llama 3.1-8B-Instruct (alternative)
docker-compose exec ollama ollama pull llama3.1:8b-instruct
```

### 4. Verify Model

```bash
docker-compose exec ollama ollama list
```

## Model Selection

### Qwen2.5-7B-Instruct (Recommended)

**Pros:**
- Hỗ trợ tiếng Việt tốt
- Kích thước vừa phải (7B parameters)
- Hiệu năng tốt trên CPU và GPU
- Instruction-following tốt

**Pull Command:**
```bash
docker-compose exec ollama ollama pull qwen2.5:7b-instruct
```

### Quantized Versions (Lighter)

```bash
# 4-bit quantization (nhẹ nhất, tốt cho CPU)
docker-compose exec ollama ollama pull qwen2.5:7b-instruct-q4_0

# 8-bit quantization (cân bằng)
docker-compose exec ollama ollama pull qwen2.5:7b-instruct-q8_0
```

### Llama 3.1-8B-Instruct (Alternative)

```bash
docker-compose exec ollama ollama pull llama3.1:8b-instruct
```

## API Testing

### Check API Status

```bash
curl http://localhost:11434/api/tags
```

### Test Generation

```bash
curl http://localhost:11434/api/generate -d '{
  "model": "qwen2.5:7b-instruct",
  "prompt": "Xin chào, bạn có thể nói tiếng Việt không?",
  "stream": false
}'
```

### Test Vietnamese

```bash
docker-compose exec ollama ollama run qwen2.5:7b-instruct "Trích xuất thông tin từ hóa đơn sau: Ngày 05/10/2024, Số hóa đơn 0012345"
```

## Configuration

### Environment Variables

```env
OLLAMA_HOST=http://ollama:11434
OLLAMA_MODEL=qwen2.5:7b-instruct
OLLAMA_TIMEOUT=300
OLLAMA_TEMPERATURE=0.1
```

### Model Parameters

- **Temperature:** 0.1 (low for consistent output)
- **Max Tokens:** 2048
- **Timeout:** 300 seconds

## GPU Support

### NVIDIA GPU

Uncomment trong `docker-compose.yml`:

```yaml
ollama:
  deploy:
    resources:
      reservations:
        devices:
          - driver: nvidia
            count: 1
            capabilities: [gpu]
```

### Apple M4 Pro Neural Engine

Ollama tự động detect và sử dụng Neural Engine nếu available.

## Performance Optimization

### Model Selection

- **CPU-only:** Use quantized models (q4_0, q8_0)
- **GPU:** Use full precision hoặc q8_0
- **Memory constrained:** Use smaller models (3B, 7B)

### Keep-Alive

Model được keep trong memory để giảm load time:

```yaml
environment:
  - OLLAMA_KEEP_ALIVE=24h
```

## Troubleshooting

### Model Not Found

```bash
# List available models
docker-compose exec ollama ollama list

# Pull model
docker-compose exec ollama ollama pull qwen2.5:7b-instruct
```

### Out of Memory

```bash
# Use quantized model
docker-compose exec ollama ollama pull qwen2.5:7b-instruct-q4_0

# Or use smaller model
docker-compose exec ollama ollama pull qwen2.5:3b-instruct
```

### API Timeout

```bash
# Increase timeout in .env
OLLAMA_TIMEOUT=600

# Check service logs
docker-compose logs ollama
```

### Service Won't Start

```bash
# Check logs
docker-compose logs ollama

# Check disk space
df -h

# Check memory
free -h
```

## Monitoring

### Check Model Size

```bash
docker-compose exec ollama ollama list
```

### Check Service Status

```bash
docker-compose ps ollama
curl http://localhost:11434/api/tags
```

### View Logs

```bash
docker-compose logs -f ollama
```

## References

- [Ollama Documentation](https://ollama.ai/docs)
- [Ollama GitHub](https://github.com/ollama/ollama)
- [Qwen Models](https://huggingface.co/Qwen)
- [Llama Models](https://huggingface.co/meta-llama)

