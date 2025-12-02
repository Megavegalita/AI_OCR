"""Benchmark API endpoints."""

import logging
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.benchmark_service import BenchmarkService

logger = logging.getLogger(__name__)
router = APIRouter()


class BenchmarkRequest(BaseModel):
    """Request model for running benchmark."""

    image_paths: Optional[List[str]] = Field(
        None,
        description="List of image paths to benchmark. If not provided, uses default test images.",
    )
    iterations: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Number of iterations per image",
    )


@router.post("/run")
async def run_benchmark(request: BenchmarkRequest):
    """
    Run OCR benchmark for VietOCR Hybrid.
    
    Args:
        request: Benchmark request with image paths and iterations
        
    Returns:
        Benchmark report
    """
    try:
        # Use default test images if not provided
        if not request.image_paths:
            resources_dir = Path("resources/img")
            if resources_dir.exists():
                image_paths = [str(p) for p in resources_dir.glob("*.png")]
                if not image_paths:
                    image_paths = [str(p) for p in resources_dir.glob("*.jpg")]
            else:
                raise HTTPException(
                    status_code=404,
                    detail="No image paths provided and default test images not found",
                )
        else:
            image_paths = request.image_paths

        if not image_paths:
            raise HTTPException(status_code=400, detail="No images found to benchmark")

        report = await BenchmarkService.run_benchmark(image_paths, request.iterations)
        return report

    except Exception as e:
        logger.error(f"Benchmark failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/report")
async def get_benchmark_report():
    """
    Get the last benchmark report.
    
    Returns:
        Last benchmark report or 404 if no report exists
    """
    report = BenchmarkService.get_last_report()
    if not report:
        raise HTTPException(status_code=404, detail="No benchmark report available")
    return report
