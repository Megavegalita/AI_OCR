# Hướng dẫn Tích hợp Ollama cho Open LLM
## Hệ thống AI OCR Hóa đơn Việt Nam

**Version:** 1.0  
**Date:** 2025-01-XX  
**Status:** Draft  
**Author:** Development Team

---

## 1. Tổng quan

### 1.1. Giới thiệu Ollama

Ollama là một công cụ mã nguồn mở cho phép chạy các Large Language Model (LLM) cục bộ trên máy tính của bạn. Ollama cung cấp:

- **Dễ sử dụng:** CLI đơn giản để pull và run models
- **API chuẩn:** RESTful API tương thích với OpenAI API
- **Tối ưu hiệu năng:** Tự động tối ưu cho CPU và GPU
- **Docker support:** Chạy được trên Docker container
- **Nhiều model:** Hỗ trợ Llama, Qwen, Mistral, và nhiều model khác

### 1.2. Tại sao sử dụng Ollama?

Trong dự án AI OCR, Ollama được sử dụng để:

1. **Information Extraction:** Trích xuất thông tin có cấu trúc từ văn bản OCR
2. **Data Normalization:** Chuẩn hóa ngày tháng, số tiền theo format chuẩn
3. **Semantic Understanding:** Hiểu ngữ nghĩa của các trường trong hóa đơn Việt Nam
4. **Cost-effective:** Chạy cục bộ, không tốn chi phí API calls
5. **Privacy:** Dữ liệu không rời khỏi server của bạn

### 1.3. Kiến trúc Tích hợp

```
┌─────────────────┐
│  FastAPI Worker │
│   (Celery)      │
└────────┬────────┘
         │ HTTP API
         │ (Port 11434)
         ▼
┌─────────────────┐
│  Ollama Service │
│   (Docker)      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  LLM Model      │
│  (Qwen/Llama)   │
└─────────────────┘
```

---

## 2. Cài đặt Ollama trên Docker

### 2.1. Prerequisites

- Docker đã được cài đặt và đang chạy
- Docker Compose (nếu sử dụng)
- Ít nhất 8GB RAM (khuyến nghị 16GB+)
- GPU (tùy chọn nhưng khuyến nghị)

### 2.2. Cài đặt Ollama Container

#### 2.2.1. Pull Ollama Image

```bash
docker pull ollama/ollama:latest
```

#### 2.2.2. Chạy Ollama Container

**Basic setup (CPU only):**
```bash
docker run -d \
  --name ollama \
  -p 11434:11434 \
  -v ollama_data:/root/.ollama \
  ollama/ollama:latest
```

**Với NVIDIA GPU:**
```bash
docker run -d \
  --name ollama \
  --gpus all \
  -p 11434:11434 \
  -v ollama_data:/root/.ollama \
  ollama/ollama:latest
```

**Với Apple Silicon (M1/M2/M4):**
```bash
docker run -d \
  --name ollama \
  --platform linux/arm64 \
  -p 11434:11434 \
  -v ollama_data:/root/.ollama \
  ollama/ollama:latest
```

### 2.3. Docker Compose Configuration

Tạo file `docker-compose.ollama.yml`:

```yaml
version: '3.8'

services:
  ollama:
    image: ollama/ollama:latest
    container_name: ollama
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    environment:
      - OLLAMA_HOST=0.0.0.0
      - OLLAMA_KEEP_ALIVE=24h
    # Uncomment for NVIDIA GPU support
    # deploy:
    #   resources:
    #     reservations:
    #       devices:
    #         - driver: nvidia
    #           count: 1
    #           capabilities: [gpu]
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:11434/api/tags"]
      interval: 30s
      timeout: 10s
      retries: 3

volumes:
  ollama_data:
    driver: local
```

Chạy với Docker Compose:
```bash
docker-compose -f docker-compose.ollama.yml up -d
```

---

## 3. Cài đặt Models

### 3.1. Models Khuyến nghị cho Dự án

#### 3.1.1. Qwen2.5-7B-Instruct (Khuyến nghị)

**Lý do:**
- Hỗ trợ tiếng Việt tốt
- Kích thước vừa phải (7B parameters)
- Hiệu năng tốt trên CPU và GPU
- Instruction-following tốt

**Cài đặt:**
```bash
docker exec -it ollama ollama pull qwen2.5:7b-instruct
```

**Quantized versions (nhẹ hơn):**
```bash
# 4-bit quantization (nhẹ nhất, chạy tốt trên CPU)
docker exec -it ollama ollama pull qwen2.5:7b-instruct-q4_0

# 8-bit quantization (cân bằng giữa chất lượng và tốc độ)
docker exec -it ollama ollama pull qwen2.5:7b-instruct-q8_0
```

#### 3.1.2. Llama 3.1-8B-Instruct (Alternative)

**Cài đặt:**
```bash
docker exec -it ollama ollama pull llama3.1:8b-instruct
```

**Quantized:**
```bash
docker exec -it ollama ollama pull llama3.1:8b-instruct-q4_0
```

#### 3.1.3. Vietnamese-specific Models (Nếu có)

Tìm kiếm các model được fine-tune cho tiếng Việt trên Hugging Face và convert sang Ollama format nếu cần.

### 3.2. Kiểm tra Models đã cài đặt

```bash
docker exec -it ollama ollama list
```

Output mẫu:
```
NAME                    ID              SIZE    MODIFIED
qwen2.5:7b-instruct     abc123def456    4.7 GB  2 hours ago
llama3.1:8b-instruct    def456ghi789    4.5 GB  1 day ago
```

### 3.3. Test Model

```bash
docker exec -it ollama ollama run qwen2.5:7b-instruct "Xin chào, bạn có thể nói tiếng Việt không?"
```

---

## 4. Tích hợp với Backend (FastAPI)

### 4.1. Cài đặt Dependencies

Thêm vào `requirements.txt`:
```txt
httpx>=0.25.0
pydantic>=2.0.0
```

### 4.2. Tạo Ollama Client Service

Tạo file `backend/app/services/ollama_service.py`:

```python
"""
Ollama LLM Service for Information Extraction.

This service provides integration with Ollama for extracting structured
information from OCR text using Large Language Models.
"""

import httpx
import logging
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from app.config import Settings

logger = logging.getLogger(__name__)


class OllamaConfig(BaseModel):
    """Configuration for Ollama service."""
    
    host: str = Field(default="http://localhost:11434", description="Ollama API host")
    model: str = Field(default="qwen2.5:7b-instruct", description="Model name")
    timeout: int = Field(default=300, description="Request timeout in seconds")
    temperature: float = Field(default=0.1, description="Temperature for generation")
    max_tokens: int = Field(default=2048, description="Maximum tokens to generate")


class OllamaService:
    """Service for interacting with Ollama LLM."""
    
    def __init__(self, config: OllamaConfig):
        """
        Initialize Ollama service.
        
        Args:
            config: Ollama configuration
        """
        self.config = config
        self.client = httpx.AsyncClient(
            base_url=config.host,
            timeout=config.timeout
        )
        self._model_loaded = False
    
    async def health_check(self) -> bool:
        """
        Check if Ollama service is available.
        
        Returns:
            True if service is available, False otherwise
        """
        try:
            response = await self.client.get("/api/tags")
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Ollama health check failed: {e}")
            return False
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Generate text using Ollama LLM.
        
        Args:
            prompt: User prompt
            system_prompt: System prompt (optional)
            **kwargs: Additional parameters (temperature, max_tokens, etc.)
        
        Returns:
            Generated text
        
        Raises:
            httpx.HTTPError: If request fails
        """
        payload = {
            "model": self.config.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": kwargs.get("temperature", self.config.temperature),
                "num_predict": kwargs.get("max_tokens", self.config.max_tokens),
            }
        }
        
        if system_prompt:
            payload["system"] = system_prompt
        
        try:
            response = await self.client.post(
                "/api/generate",
                json=payload
            )
            response.raise_for_status()
            result = response.json()
            return result.get("response", "")
        except httpx.HTTPError as e:
            logger.error(f"Ollama API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in Ollama generate: {e}")
            raise
    
    async def extract_invoice_info(
        self,
        ocr_text: str
    ) -> Dict[str, Any]:
        """
        Extract structured information from OCR text.
        
        Args:
            ocr_text: Raw text from OCR
        
        Returns:
            Dictionary with extracted invoice information
        """
        system_prompt = """Bạn là một trợ lý AI chuyên xử lý dữ liệu kế toán Việt Nam. 
Nhiệm vụ của bạn là trích xuất thông tin từ văn bản OCR của một hóa đơn và trả về kết quả dưới dạng JSON chuẩn.

Chỉ trả về JSON, không kèm lời dẫn hay giải thích.
Nếu một trường không có thông tin, hãy để giá trị là null.

Cấu trúc JSON bắt buộc:
{
  "invoice_serial": "Ký hiệu mẫu số và ký hiệu hóa đơn (VD: 1K25DAA)",
  "invoice_number": "Số hóa đơn (VD: 0012345)",
  "date": "Ngày hóa đơn định dạng YYYY-MM-DD",
  "seller": {
    "name": "Tên người bán",
    "tax_id": "Mã số thuế người bán (chỉ lấy số)",
    "address": "Địa chỉ người bán"
  },
  "buyer": {
    "name": "Tên người mua",
    "tax_id": "MST người mua"
  },
  "total_amount_pre_tax": "Tổng tiền trước thuế (số nguyên)",
  "tax_rate": "Thuế suất (%)",
  "tax_amount": "Tiền thuế (số nguyên)",
  "total_amount": "Tổng thanh toán (số nguyên)",
  "line_items": [
    {
      "name": "Tên hàng hóa",
      "unit": "Đơn vị tính",
      "quantity": "Số lượng",
      "unit_price": "Đơn giá (số nguyên)",
      "amount": "Thành tiền (số nguyên)"
    }
  ]
}

Lưu ý đặc biệt:
1. Chuẩn hóa ngày tháng về ISO 8601 (YYYY-MM-DD). Ví dụ: 'ngày 05 tháng 10 năm 2024' -> '2024-10-05'.
2. Loại bỏ dấu phân cách hàng nghìn (dấu chấm hoặc phẩy) trong các trường tiền tệ. Ví dụ: '10.000.000' -> 10000000.
3. Mã số thuế phải là chuỗi số liền mạch.
4. Nếu không tìm thấy thông tin, để giá trị null."""
        
        user_prompt = f"""Đây là nội dung văn bản OCR từ hóa đơn:

```
{ocr_text}
```

Hãy thực hiện trích xuất."""
        
        try:
            response_text = await self.generate(
                prompt=user_prompt,
                system_prompt=system_prompt,
                temperature=0.1  # Low temperature for consistent output
            )
            
            # Parse JSON from response
            import json
            import re
            
            # Extract JSON from response (handle markdown code blocks)
            json_match = re.search(r'```json\s*(\{.*?\})\s*```', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                # Try to find JSON object directly
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    json_str = json_match.group(0)
                else:
                    raise ValueError("No JSON found in response")
            
            result = json.loads(json_str)
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from Ollama response: {e}")
            logger.error(f"Response text: {response_text}")
            raise ValueError(f"Invalid JSON response from LLM: {e}")
        except Exception as e:
            logger.error(f"Error extracting invoice info: {e}")
            raise
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()
```

### 4.3. Configuration

**Database Configuration:** Cấu hình database (PostgreSQL, Redis) được lưu trong [`database/database.json`](../../database/database.json)

Thêm vào `backend/app/config.py`:

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # ... existing settings ...
    
    # Ollama Configuration
    ollama_host: str = "http://ollama:11434"  # Use service name in Docker
    ollama_model: str = "qwen2.5:7b-instruct"
    ollama_timeout: int = 300
    ollama_temperature: float = 0.1
    
    class Config:
        env_file = ".env"
```

### 4.4. Dependency Injection

Tạo file `backend/app/dependencies.py`:

```python
from functools import lru_cache
from app.services.ollama_service import OllamaService, OllamaConfig
from app.config import Settings

@lru_cache()
def get_ollama_service() -> OllamaService:
    """Get Ollama service singleton."""
    settings = Settings()
    config = OllamaConfig(
        host=settings.ollama_host,
        model=settings.ollama_model,
        timeout=settings.ollama_timeout,
        temperature=settings.ollama_temperature
    )
    return OllamaService(config)
```

### 4.5. Sử dụng trong Celery Worker

Tạo file `backend/app/worker/tasks.py`:

```python
from celery import Task
from app.services.ollama_service import OllamaService
from app.dependencies import get_ollama_service

class InvoiceProcessingTask(Task):
    """Task for processing invoice OCR."""
    
    def __init__(self):
        self.ollama_service = get_ollama_service()
    
    async def run(self, invoice_id: str, ocr_text: str):
        """
        Process invoice OCR text and extract structured information.
        
        Args:
            invoice_id: Invoice ID
            ocr_text: Raw OCR text
        
        Returns:
            Extracted invoice information
        """
        # Extract information using Ollama
        invoice_info = await self.ollama_service.extract_invoice_info(ocr_text)
        
        # Validate and normalize data
        validated_info = self._validate_and_normalize(invoice_info)
        
        # Save to database
        await self._save_to_database(invoice_id, validated_info)
        
        return validated_info
    
    def _validate_and_normalize(self, info: dict) -> dict:
        """Validate and normalize extracted information."""
        # Implementation here
        pass
    
    async def _save_to_database(self, invoice_id: str, info: dict):
        """Save to database."""
        # Implementation here
        pass
```

---

## 5. Docker Compose Integration

### 5.1. Thêm Ollama vào docker-compose.yml

```yaml
version: '3.8'

services:
  # ... existing services ...
  
  ollama:
    image: ollama/ollama:latest
    container_name: ollama
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    environment:
      - OLLAMA_HOST=0.0.0.0
      - OLLAMA_KEEP_ALIVE=24h
    # Uncomment for NVIDIA GPU
    # deploy:
    #   resources:
    #     reservations:
    #       devices:
    #         - driver: nvidia
    #           count: 1
    #           capabilities: [gpu]
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:11434/api/tags"]
      interval: 30s
      timeout: 10s
      retries: 3
    networks:
      - app_network

  # Update worker to depend on ollama
  worker:
    build: ./backend
    command: celery -A app.worker worker --loglevel=info --concurrency=2
    depends_on:
      - db
      - redis
      - ollama  # Add dependency
    environment:
      OLLAMA_HOST: http://ollama:11434  # Use service name
      OLLAMA_MODEL: qwen2.5:7b-instruct
    networks:
      - app_network

volumes:
  # ... existing volumes ...
  ollama_data:

networks:
  app_network:
    driver: bridge
```

### 5.2. Khởi động và Cài đặt Model

```bash
# Start services
docker-compose up -d

# Wait for Ollama to be ready
sleep 10

# Pull model
docker-compose exec ollama ollama pull qwen2.5:7b-instruct

# Verify
docker-compose exec ollama ollama list
```

---

## 6. Testing

### 6.1. Test Ollama Service

Tạo file `backend/tests/test_ollama_service.py`:

```python
import pytest
from app.services.ollama_service import OllamaService, OllamaConfig

@pytest.fixture
def ollama_config():
    """Fixture for Ollama config."""
    return OllamaConfig(
        host="http://localhost:11434",
        model="qwen2.5:7b-instruct"
    )

@pytest.fixture
def ollama_service(ollama_config):
    """Fixture for Ollama service."""
    return OllamaService(ollama_config)

@pytest.mark.asyncio
async def test_health_check(ollama_service):
    """Test Ollama health check."""
    is_healthy = await ollama_service.health_check()
    assert is_healthy is True

@pytest.mark.asyncio
async def test_generate(ollama_service):
    """Test text generation."""
    response = await ollama_service.generate("Xin chào")
    assert isinstance(response, str)
    assert len(response) > 0

@pytest.mark.asyncio
async def test_extract_invoice_info(ollama_service):
    """Test invoice information extraction."""
    ocr_text = """
    HÓA ĐƠN BÁN HÀNG
    Ngày: 05/10/2024
    Số: 0012345
    Ký hiệu: 1K25DAA
    
    Người bán: Công ty ABC
    MST: 0123456789
    Địa chỉ: 123 Đường XYZ, Quận 1, TP.HCM
    
    Người mua: Công ty DEF
    MST: 9876543210
    
    Tổng tiền: 10.000.000
    Thuế: 1.000.000
    Tổng thanh toán: 11.000.000
    """
    
    result = await ollama_service.extract_invoice_info(ocr_text)
    
    assert "invoice_number" in result
    assert "date" in result
    assert "seller" in result
    assert "buyer" in result
    assert result["date"] == "2024-10-05"
```

### 6.2. Run Tests

```bash
pytest backend/tests/test_ollama_service.py -v
```

---

## 7. Monitoring và Troubleshooting

### 7.1. Monitoring

**Check Ollama status:**
```bash
docker exec -it ollama ollama list
docker stats ollama
```

**Check API:**
```bash
curl http://localhost:11434/api/tags
```

**Check logs:**
```bash
docker logs ollama -f
```

### 7.2. Troubleshooting

**Model không load được:**
- Kiểm tra RAM/VRAM đủ không
- Thử model nhỏ hơn (quantized version)
- Check logs: `docker logs ollama`

**API timeout:**
- Tăng timeout trong config
- Kiểm tra network connectivity
- Verify model đã được pull

**Out of Memory:**
- Sử dụng quantized model (q4_0)
- Giảm batch size
- Tăng swap space

---

## 8. Performance Optimization

### 8.1. Model Selection

- **CPU-only:** Sử dụng quantized models (q4_0, q8_0)
- **GPU:** Sử dụng full precision hoặc q8_0
- **Memory constrained:** Sử dụng smaller models (3B, 7B)

### 8.2. Caching

Cache các prompt tương tự để giảm số lượng API calls:

```python
from functools import lru_cache
import hashlib

class OllamaService:
    def __init__(self, config):
        # ... existing code ...
        self.cache = {}
    
    def _get_cache_key(self, prompt: str) -> str:
        """Generate cache key."""
        return hashlib.md5(prompt.encode()).hexdigest()
    
    async def generate(self, prompt: str, **kwargs):
        """Generate with caching."""
        cache_key = self._get_cache_key(prompt)
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        result = await self._generate_internal(prompt, **kwargs)
        self.cache[cache_key] = result
        return result
```

### 8.3. Batch Processing

Nếu có nhiều hóa đơn, có thể batch process:

```python
async def batch_extract(self, ocr_texts: list[str]) -> list[dict]:
    """Extract information from multiple invoices."""
    tasks = [self.extract_invoice_info(text) for text in ocr_texts]
    results = await asyncio.gather(*tasks)
    return results
```

---

## 9. Security Considerations

1. **Network Security:** Chỉ expose Ollama API trong Docker network, không public ra internet
2. **Input Validation:** Validate và sanitize tất cả input từ OCR
3. **Rate Limiting:** Implement rate limiting để tránh abuse
4. **Model Security:** Chỉ sử dụng models từ trusted sources

---

## 10. Configuration Files

- **Database Configuration:** [`database/database.json`](../../database/database.json)
  - PostgreSQL connection settings
  - Redis connection settings (for Celery broker)
  - Qdrant vector database settings (if used)

## 11. References

- [Ollama Official Documentation](https://ollama.ai/docs)
- [Ollama GitHub](https://github.com/ollama/ollama)
- [Qwen2.5 Models](https://huggingface.co/Qwen)
- [Llama 3.1 Models](https://huggingface.co/meta-llama)

---

**Document Control:**
- **Version History:**
  - v1.0 (2025-01-XX): Initial draft

