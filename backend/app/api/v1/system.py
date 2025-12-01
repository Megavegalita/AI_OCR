"""System information endpoints."""

from fastapi import APIRouter
from pydantic import BaseModel

from app.config import get_settings

router = APIRouter()
settings = get_settings()


class SystemInfoResponse(BaseModel):
    """System information response model."""

    app_name: str
    version: str
    environment: str
    features: dict[str, bool]


@router.get("/system/info", response_model=SystemInfoResponse)
async def get_system_info() -> SystemInfoResponse:
    """Get system information."""
    return SystemInfoResponse(
        app_name=settings.app_name,
        version=settings.app_version,
        environment="development" if settings.debug else "production",
        features={
            "ocr": True,
            "llm": True,
            "extraction": True,
            "validation": True,
        },
    )

