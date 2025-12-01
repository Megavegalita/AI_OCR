"""OCR Benchmark API endpoints."""

import logging
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel

from app.services.benchmark_service import BenchmarkService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/benchmark", tags=["benchmark"])


class BenchmarkRequest(BaseModel):
    """Benchmark request model."""

    image_paths: Optional[List[str]] = None
    iterations: int = 3
    engines: Optional[List[str]] = None  # ["vietocr", "paddleocr", "hybrid"]


class BenchmarkResult(BaseModel):
    """Benchmark result model."""

    engine: str
    device: str
    avg_time: float
    min_time: float
    max_time: float
    std_dev: float
    text_length: int
    throughput: Optional[float] = None
    sample_text: str


class BenchmarkReport(BaseModel):
    """Benchmark report model."""

    total_images: int
    results: List[BenchmarkResult]
    summary: dict
    recommendations: List[str]


@router.post("/run", response_model=BenchmarkReport)
async def run_benchmark(
    request: BenchmarkRequest,
    file: Optional[UploadFile] = File(None),
):
    """
    Run OCR benchmark comparison.

    Args:
        request: Benchmark configuration
        file: Optional image file to test

    Returns:
        BenchmarkReport với kết quả so sánh
    """
    try:
        # Get image paths
        image_paths = request.image_paths or []
        
        # If file uploaded, add to paths
        if file:
            # Save uploaded file temporarily
            upload_dir = Path("resources/benchmark")
            upload_dir.mkdir(parents=True, exist_ok=True)
            file_path = upload_dir / file.filename
            with open(file_path, "wb") as f:
                content = await file.read()
                f.write(content)
            image_paths.append(str(file_path))

        if not image_paths:
            # Use default test images
            img_dir = Path("resources/img")
            image_paths = [str(img) for img in sorted(img_dir.glob("*.png"))[:4]]

        if not image_paths:
            raise HTTPException(
                status_code=400,
                detail="No images provided for benchmarking",
            )

        # Run benchmark
        engines = request.engines or ["vietocr", "paddleocr", "hybrid"]
        report = await BenchmarkService.run_benchmark(
            image_paths=image_paths,
            iterations=request.iterations,
            engines=engines,
        )

        return report

    except Exception as e:
        logger.error(f"Benchmark failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/report", response_model=BenchmarkReport)
async def get_last_report():
    """
    Get last benchmark report.

    Returns:
        Last benchmark report
    """
    try:
        report = await BenchmarkService.get_last_report()
        if not report:
            raise HTTPException(
                status_code=404,
                detail="No benchmark report found. Run benchmark first.",
            )
        return report
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get report: {e}")
        raise HTTPException(status_code=500, detail=str(e))

