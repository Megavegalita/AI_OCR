"""Health check endpoints."""

from fastapi import APIRouter, status
from pydantic import BaseModel

from app.db.database import check_database_connection, check_redis_connection

router = APIRouter()


class HealthResponse(BaseModel):
    """Health check response model."""

    status: str
    services: dict[str, str]
    version: str


@router.get("/health", status_code=status.HTTP_200_OK, response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint."""
    # Check services
    db_status = await check_database_connection()
    redis_status = await check_redis_connection()

    services = {
        "database": "healthy" if db_status else "unhealthy",
        "redis": "healthy" if redis_status else "unhealthy",
    }

    overall_status = "healthy" if all(services.values()) else "degraded"

    return HealthResponse(
        status=overall_status,
        services=services,
        version="0.1.0",
    )


@router.get("/health/live", status_code=status.HTTP_200_OK)
async def liveness() -> dict[str, str]:
    """Liveness probe."""
    return {"status": "alive"}


@router.get("/health/ready", status_code=status.HTTP_200_OK)
async def readiness() -> dict[str, str]:
    """Readiness probe."""
    db_status = await check_database_connection()
    redis_status = await check_redis_connection()

    if db_status and redis_status:
        return {"status": "ready"}
    return {"status": "not_ready"}

