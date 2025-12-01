# Project Structure Standards

## Overview
Cấu trúc dự án chuẩn cho hệ thống **AI OCR Hóa đơn Việt Nam**.

## Root Structure

```
AI_OCR/
├── backend/                   # FastAPI Backend
├── frontend/                  # React PWA + Next.js Admin Dashboard
├── docs/                      # Documentation
│   ├── BRA.md                 # Business Requirements Analysis
│   ├── SA.md                  # Solution Architecture
│   ├── ollama_integration.md  # Ollama Integration Guide
│   └── research/              # Research documents
├── database/                  # Database configuration
│   └── database.json         # Database connection configs
├── standard/                  # Development Standards
├── .cursor/                   # Cursor IDE commands
│   └── commands/             # Quick commands
├── docker-compose.yml         # Docker services
├── .gitignore
└── README.md
```

## Backend Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py               # FastAPI app entry point
│   ├── config.py             # Configuration (Pydantic Settings)
│   ├── models/               # Pydantic models
│   │   ├── __init__.py
│   │   ├── invoice.py        # Invoice request/response models
│   │   └── common.py         # Common models
│   ├── services/             # Business logic services
│   │   ├── __init__.py
│   │   ├── ocr_service.py    # PaddleOCR service
│   │   ├── llm_service.py    # Ollama LLM service
│   │   ├── extraction_service.py  # Information extraction
│   │   └── validation_service.py  # Data validation
│   ├── api/                  # API route handlers
│   │   ├── __init__.py
│   │   ├── invoices.py        # Invoice endpoints
│   │   ├── health.py          # Health check endpoints
│   │   └── system.py          # System info endpoints
│   ├── worker/               # Celery workers
│   │   ├── __init__.py
│   │   ├── celery_app.py     # Celery app configuration
│   │   └── tasks.py          # Background tasks
│   ├── db/                   # Database clients
│   │   ├── __init__.py
│   │   └── metadata_db.py    # PostgreSQL client
│   └── utils/                # Utility functions
│       ├── __init__.py
│       ├── image_processing.py
│       ├── hardware_detector.py  # Hardware detection
│       └── file_storage.py      # MinIO client
├── tests/                    # Tests
│   ├── __init__.py
│   ├── conftest.py           # Pytest fixtures
│   ├── test_services/
│   │   ├── test_face_detection.py
│   │   ├── test_face_recognition.py
│   │   ├── test_liveness.py
│   │   └── test_tts_service.py
│   ├── test_api/
│   │   ├── test_enrollment.py
│   │   ├── test_recognition.py
│   │   └── test_tts.py
│   └── test_utils/
├── requirements.txt          # Production dependencies
├── requirements-dev.txt       # Development dependencies
├── .env.example              # Environment variables template
├── Dockerfile
└── README.md
```

## Frontend Structure

```
frontend/
├── pwa/                    # Progressive Web App (Mobile)
│   ├── src/
│   │   ├── components/
│   │   │   ├── CameraCapture.tsx
│   │   │   ├── DocumentScanner.tsx  # jscanify integration
│   │   │   └── ImagePreview.tsx
│   │   ├── lib/
│   │   │   ├── ocr-client.ts
│   │   │   └── api-client.ts
│   │   ├── hooks/
│   │   │   └── use-camera.ts
│   │   └── App.tsx
│   ├── vite.config.ts
│   ├── package.json
│   └── public/
│       └── manifest.json   # PWA manifest
│
└── admin/                  # Next.js Admin Dashboard
    ├── app/
    │   ├── layout.tsx      # Root layout
    │   ├── page.tsx        # Dashboard home
    │   ├── invoices/
    │   │   ├── page.tsx    # Invoice list
    │   │   └── [id]/
    │   │       └── page.tsx  # Invoice detail
    │   └── api/            # API routes (proxy)
    ├── components/
    │   ├── ui/             # Shadcn UI components
    │   ├── InvoiceList.tsx
    │   ├── InvoiceDetail.tsx
    │   └── InvoiceReview.tsx  # Side-by-side review
    ├── lib/
    │   ├── api-client.ts
    │   └── utils.ts
    ├── types/
    │   └── invoice.ts
    ├── package.json
    ├── tsconfig.json
    ├── next.config.js
    └── tailwind.config.ts

## File Naming Conventions

### Python (Backend)
- **Modules**: `snake_case.py` (`face_detection.py`, `tts_service.py`)
- **Classes**: `PascalCase` (`FaceDetectionService`, `TTSService`)
- **Functions**: `snake_case` (`detect_faces`, `generate_tts`)
- **Constants**: `UPPER_SNAKE_CASE` (`MAX_FACES = 10`)

### TypeScript (Frontend)
- **Components**: `PascalCase.tsx` (`CameraGuide.tsx`, `TTSPlayer.tsx`)
- **Utilities**: `camelCase.ts` (`camera.ts`, `ttsClient.ts`)
- **Types/Interfaces**: `camelCase.ts` (`enrollment.ts`, `recognition.ts`)
- **Hooks**: `use-kebab-case.ts` (`use-camera.ts`, `use-tts.ts`)

## Module Organization

### Service Layer (Backend)
- One service per domain (face detection, recognition, TTS)
- Services are stateless (or manage their own state)
- Use dependency injection for dependencies

### Component Layer (Frontend)
- One component per UI feature
- Components should be small and focused
- Use composition over inheritance

## Configuration Management

### Backend Config
```python
# backend/app/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "checkin"
    postgres_user: str = "postgres"
    postgres_password: str = ""
    
    # Qdrant
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    
    # TTS
    tts_model_name: str = "vinai/vinai-tts"
    tts_device: str = "mps"  # mps or cpu
    
    # Face Recognition
    recognition_threshold: float = 0.5
    liveness_threshold: float = 0.7
    
    class Config:
        env_file = ".env"
```

### Frontend Config
```typescript
// frontend/lib/config.ts
export const config = {
  backendUrl: process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000',
  apiTimeout: 30000,
  maxImageSize: 5 * 1024 * 1024, // 5MB
} as const;
```

## Import Organization

### Python
```python
# Standard library
import asyncio
from typing import Optional, List

# Third-party
import numpy as np
import torch
from fastapi import APIRouter, Depends
from pydantic import BaseModel

# Local
from app.models.enrollment import EnrollmentRequest
from app.services.face_detection import FaceDetectionService
```

### TypeScript
```typescript
// React
import { useState, useEffect } from 'react';

// Next.js
import { NextRequest, NextResponse } from 'next/server';

// Third-party
import { Button } from '@/components/ui/button';

// Local
import { CameraGuide } from '@/components/CameraGuide';
import { generateTTS } from '@/lib/tts-client';
```

## Testing Structure

### Backend Tests
- Mirror source structure
- `test_` prefix for test files
- Use pytest fixtures for setup

### Frontend Tests
- Co-locate with components or separate `__tests__` folders
- Use Vitest or Jest
- Test user interactions, not implementation

## Documentation Structure

- **README.md**: Project overview, setup instructions
- **docs/**: Detailed documentation
- **Docstrings**: Inline code documentation
- **Comments**: Explain "why", not "what"

## Git Structure

### Branch Naming
- `main`: Production-ready code
- `develop`: Development branch
- `feature/<name>`: New features
- `fix/<name>`: Bug fixes
- `refactor/<name>`: Refactoring

### Commit Messages
- Use conventional commits: `feat:`, `fix:`, `refactor:`, `docs:`
- Be descriptive and concise

## References
- FastAPI Project Structure: https://fastapi.tiangolo.com/tutorial/bigger-applications/
- Next.js App Router: https://nextjs.org/docs/app
- Python Project Structure: https://docs.python-guide.org/writing/structure/

