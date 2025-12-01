# Python Backend Development Standards

## Overview
Tiêu chuẩn phát triển cho Backend Python/FastAPI của hệ thống Nhận diện Khuôn mặt.

## Tech Stack
- **Framework**: FastAPI (Python 3.10+)
- **Async**: asyncio, async/await patterns
- **Validation**: Pydantic v2
- **Database**: asyncpg (PostgreSQL), qdrant-client (Qdrant)
- **AI/ML**: PyTorch với MPS support, transformers (Hugging Face)
- **Image Processing**: OpenCV (cv2)

## Code Style

### PEP 8 Compliance
- 4 spaces cho indentation
- Line length: < 100 characters
- Use `black` for formatting
- Use `ruff` for linting
- Use `mypy` for type checking

### Type Hints
- **Required**: Tất cả function parameters và return types phải có type hints
- **Use**: `typing` module cho complex types
- **Pydantic**: Dùng Pydantic models cho API request/response

```python
from typing import Optional, List
from pydantic import BaseModel

def process_face(
    image: np.ndarray,
    threshold: float = 0.5
) -> Optional[dict[str, float]]:
    """Process face detection."""
    pass

class EnrollmentRequest(BaseModel):
    user_id: str
    name: str
    images: List[bytes]
```

### Documentation & Docstrings
- **Module Docstrings**: Mỗi file Python phải bắt đầu bằng docstring mô tả mục đích, dependencies chính và side-effects.
- **Public API Docstrings**: Tất cả public functions, classes, methods, async coroutines, background tasks phải có docstring dạng reStructuredText (PEP-257).  
  - Sử dụng các section `Args`, `Returns`, `Raises`, `Yields`, `Examples` khi phù hợp.
  - Ghi rõ kiểu dữ liệu, đơn vị đo, giá trị mặc định và điều kiện tiền/ hậu.
- **Service/DB Layer**: Docstring cần mô tả luồng dữ liệu, truy vấn chính, transaction boundary, kết nối ngoài (Redis, Qdrant, ...).
- **Pydantic Models**: Sử dụng field description (qua `Field(description=...)`) và docstring class để giải thích validation rules quan trọng.
- **Tests**: Các fixture phức tạp và helper utilities phải có docstring giải thích mục đích sử dụng.
- **Inline Comments**: Hạn chế, chỉ dùng cho thuật toán khó hoặc workaround; luôn cập nhật khi logic thay đổi.
- **Documentation Debt**: Pull request bị từ chối nếu docstring thiếu/không khớp behaviour hoặc không mô tả lỗi mới.

### Function Naming
- Use lowercase with underscores: `detect_faces`, `extract_features`
- Use descriptive names with verbs: `is_valid_pose`, `calculate_similarity`
- Boolean functions: prefix with `is_`, `has_`, `can_`

### Error Handling
- Use specific exception types
- Early returns for error conditions
- Logging với proper levels

```python
import logging
from fastapi import HTTPException

logger = logging.getLogger(__name__)

async def recognize_face(image: bytes) -> dict:
    if not image:
        logger.error("Empty image provided")
        raise HTTPException(status_code=400, detail="Image is required")
    
    try:
        result = await face_service.recognize(image)
        return result
    except ModelLoadError as e:
        logger.error(f"Model load failed: {e}")
        raise HTTPException(status_code=500, detail="Model unavailable")
    except Exception as e:
        logger.exception("Unexpected error in face recognition")
        raise HTTPException(status_code=500, detail="Internal server error")
```

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app entry point
│   ├── config.py               # Configuration (Pydantic Settings)
│   ├── models/                 # Pydantic models
│   │   ├── __init__.py
│   │   ├── enrollment.py
│   │   ├── recognition.py
│   │   └── tts.py
│   ├── services/               # Business logic
│   │   ├── __init__.py
│   │   ├── face_detection.py
│   │   ├── face_recognition.py
│   │   ├── liveness_detection.py
│   │   └── tts_service.py
│   ├── api/                    # API routes
│   │   ├── __init__.py
│   │   ├── enrollment.py
│   │   ├── recognition.py
│   │   └── tts.py
│   ├── db/                     # Database clients
│   │   ├── __init__.py
│   │   ├── vector_db.py        # Qdrant client
│   │   └── metadata_db.py      # PostgreSQL client
│   └── utils/                  # Utilities
│       ├── __init__.py
│       ├── image_processing.py
│       └── coreml_utils.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # Pytest fixtures
│   ├── test_services/
│   ├── test_api/
│   └── test_utils/
├── requirements.txt
├── requirements-dev.txt
└── Dockerfile
```

## FastAPI Best Practices

### Route Definition
```python
from fastapi import APIRouter, Depends, HTTPException
from app.models.recognition import RecognitionRequest, RecognitionResponse
from app.services.face_recognition import FaceRecognitionService

router = APIRouter(prefix="/api/recognition", tags=["recognition"])

@router.post("/", response_model=RecognitionResponse)
async def recognize(
    request: RecognitionRequest,
    service: FaceRecognitionService = Depends(get_face_recognition_service)
) -> RecognitionResponse:
    """Recognize face from image."""
    result = await service.recognize(request.image)
    return RecognitionResponse(**result)
```

### Dependency Injection
```python
from functools import lru_cache
from app.services.tts_service import TTSService
from app.config import Settings

@lru_cache()
def get_tts_service() -> TTSService:
    """Get TTS service singleton."""
    settings = Settings()
    return TTSService(settings.tts_model_name, device="mps")
```

### Async Patterns
- Use `async def` for I/O operations (database, API calls, file I/O)
- Use `await` for async operations
- Avoid blocking operations in async functions

```python
async def save_enrollment(
    user_id: str,
    embeddings: list[list[float]]
) -> bool:
    """Save enrollment to database."""
    # Async database operation
    async with db_pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO enrollments ...",
            user_id, embeddings
        )
    return True
```

## Pydantic Models

### Request/Response Models
```python
from pydantic import BaseModel, Field, validator
from typing import List, Optional

class EnrollmentRequest(BaseModel):
    user_id: str = Field(..., min_length=1, max_length=100)
    name: str = Field(..., min_length=1, max_length=200)
    images: List[bytes] = Field(..., min_items=5, max_items=5)
    
    @validator('images')
    def validate_image_count(cls, v):
        if len(v) != 5:
            raise ValueError('Must provide exactly 5 images')
        return v

class RecognitionResponse(BaseModel):
    user_id: Optional[str] = None
    name: Optional[str] = None
    confidence: float = Field(..., ge=0.0, le=1.0)
    recognized: bool
```

## Service Layer Pattern

### Service Structure
```python
from typing import Optional
import numpy as np
import torch
from app.config import Settings

class FaceRecognitionService:
    """Service for face recognition."""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.device = self._get_device()
        self.model = None  # Lazy loading
    
    def _get_device(self) -> str:
        """Get device (MPS or CPU)."""
        if torch.backends.mps.is_available():
            return "mps"
        return "cpu"
    
    async def load_model(self) -> None:
        """Lazy load model."""
        if self.model is None:
            # Load model logic
            pass
    
    async def recognize(
        self,
        image: np.ndarray
    ) -> Optional[dict[str, any]]:
        """Recognize face from image."""
        await self.load_model()
        # Recognition logic
        pass
```

## Database Patterns

### Connection Pooling
```python
import asyncpg
from app.config import Settings

class MetadataDB:
    """PostgreSQL client with connection pooling."""
    
    def __init__(self, settings: Settings):
        self.pool: Optional[asyncpg.Pool] = None
        self.settings = settings
    
    async def connect(self) -> None:
        """Create connection pool."""
        self.pool = await asyncpg.create_pool(
            host=self.settings.postgres_host,
            port=self.settings.postgres_port,
            database=self.settings.postgres_db,
            user=self.settings.postgres_user,
            password=self.settings.postgres_password,
            min_size=5,
            max_size=20
        )
    
    async def close(self) -> None:
        """Close connection pool."""
        if self.pool:
            await self.pool.close()
```

### Vector Database (Qdrant)
```python
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

class VectorDB:
    """Qdrant client for vector storage."""
    
    def __init__(self, settings: Settings):
        self.client = QdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port
        )
        self.collection_name = "face_embeddings"
    
    async def upsert_embedding(
        self,
        user_id: str,
        embedding: list[float],
        metadata: dict
    ) -> bool:
        """Upsert face embedding."""
        points = [{
            "id": user_id,
            "vector": embedding,
            "payload": metadata
        }]
        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )
        return True
```

## AI/ML Model Integration

### Model Loading với MPS
```python
import torch
from transformers import pipeline

class TTSService:
    """TTS service with VINAI TTS."""
    
    def __init__(self, model_name: str = "vinai/vinai-tts"):
        self.model_name = model_name
        self.device = self._get_device()
        self.pipeline = None
    
    def _get_device(self) -> str:
        """Get device with fallback."""
        if torch.backends.mps.is_available():
            try:
                # Test MPS
                torch.zeros(1, device="mps")
                return "mps"
            except Exception:
                logger.warning("MPS available but failed, using CPU")
                return "cpu"
        return "cpu"
    
    async def load_model(self) -> None:
        """Lazy load TTS model."""
        if self.pipeline is None:
            try:
                self.pipeline = pipeline(
                    "text-to-speech",
                    model=self.model_name,
                    device=self.device
                )
            except Exception as e:
                logger.error(f"Failed to load TTS model: {e}")
                # Fallback to CPU
                self.device = "cpu"
                self.pipeline = pipeline(
                    "text-to-speech",
                    model=self.model_name,
                    device="cpu"
                )
```

### Caching Strategy
```python
from functools import lru_cache
from typing import Optional
import hashlib

class TTSService:
    def __init__(self):
        self.cache: dict[str, bytes] = {}
    
    def _get_cache_key(self, text: str, language: str) -> str:
        """Generate cache key."""
        return hashlib.md5(f"{text}:{language}".encode()).hexdigest()
    
    async def generate(
        self,
        text: str,
        language: str = "vi"
    ) -> bytes:
        """Generate TTS audio with caching."""
        cache_key = self._get_cache_key(text, language)
        
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        audio = await self._generate_audio(text, language)
        self.cache[cache_key] = audio
        return audio
```

## Testing Standards

### Unit Tests
```python
import pytest
from app.services.face_detection import FaceDetectionService

@pytest.fixture
def face_detection_service():
    """Fixture for face detection service."""
    return FaceDetectionService()

@pytest.mark.asyncio
async def test_detect_faces_success(face_detection_service):
    """Test successful face detection."""
    image = load_test_image()
    result = await face_detection_service.detect(image)
    assert result is not None
    assert len(result["faces"]) > 0

@pytest.mark.asyncio
async def test_detect_faces_no_face(face_detection_service):
    """Test detection with no face."""
    image = load_test_image_no_face()
    result = await face_detection_service.detect(image)
    assert result is None or len(result["faces"]) == 0
```

### Integration Tests
```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_enrollment_endpoint():
    """Test enrollment API endpoint."""
    response = client.post(
        "/api/enrollment",
        json={
            "user_id": "test_001",
            "name": "Test User",
            "images": [base64_image1, base64_image2, ...]
        }
    )
    assert response.status_code == 200
    assert response.json()["success"] is True
```

## Logging

### Logging Configuration
```python
import logging
from app.config import Settings

def setup_logging(settings: Settings):
    """Setup logging configuration."""
    logging.basicConfig(
        level=logging.INFO if settings.debug else logging.WARNING,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler("app.log"),
            logging.StreamHandler()
        ]
    )
```

### Logging Usage
```python
import logging

logger = logging.getLogger(__name__)

async def process_recognition(image: bytes):
    """Process face recognition."""
    logger.info("Starting face recognition")
    try:
        result = await recognize(image)
        logger.info(f"Recognition successful: {result['user_id']}")
        return result
    except Exception as e:
        logger.error(f"Recognition failed: {e}", exc_info=True)
        raise
```

## Performance Optimization

### Async Best Practices
- Use `async def` for I/O-bound operations
- Use `asyncio.gather()` for parallel operations
- Avoid blocking calls in async functions

```python
async def process_multiple_faces(images: list[bytes]):
    """Process multiple faces in parallel."""
    tasks = [recognize_face(img) for img in images]
    results = await asyncio.gather(*tasks)
    return results
```

### Memory Management
- Lazy load models
- Clear cache periodically
- Use generators for large datasets

## Security

### Input Validation
- Always validate input với Pydantic
- Sanitize file paths
- Validate image formats and sizes

### Secrets Management
- Use environment variables
- Never hardcode credentials
- Use `.env` files (not committed)

## Documentation

### Docstrings
```python
async def recognize_face(
    image: bytes,
    threshold: float = 0.5
) -> Optional[dict[str, any]]:
    """
    Recognize face from image.
    
    Args:
        image: Image bytes in JPEG/PNG format
        threshold: Similarity threshold (0.0-1.0)
    
    Returns:
        Dictionary with user_id, name, confidence if recognized,
        None if not recognized
    
    Raises:
        HTTPException: If image is invalid or model unavailable
    """
    pass
```

## References
- FastAPI: https://fastapi.tiangolo.com/
- Pydantic: https://docs.pydantic.dev/
- PEP 8: https://pep8.org/
- PyTorch MPS: https://pytorch.org/docs/stable/notes/mps.html

