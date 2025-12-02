#!/bin/bash
# Run Celery worker locally on macOS to use Apple Silicon GPU (MPS)

set -e

echo "=== Starting Celery Worker Locally (macOS) ==="
echo "This will use Apple Silicon GPU (MPS) for VietOCR"
echo ""

# Check if we're on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "⚠️  Warning: This script is designed for macOS"
    echo "   GPU acceleration may not work on other platforms"
fi

# Set environment variables
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/ai_ocr"
export REDIS_URL="redis://localhost:6379/0"
export MINIO_ENDPOINT="localhost:9000"
export MINIO_ACCESS_KEY="minioadmin"
export MINIO_SECRET_KEY="minio_password"
export OLLAMA_HOST="http://localhost:11434"
export OCR_USE_GPU="true"

# Change to backend directory
cd "$(dirname "$0")/../backend"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies if needed
if [ ! -f "venv/.deps_installed" ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    touch venv/.deps_installed
fi

# Run Celery worker
echo "Starting Celery worker..."
echo "Queue: ocr_tasks"
echo "GPU: Enabled (MPS for Apple Silicon)"
echo ""

# Optimize concurrency for Apple Silicon (M4 Pro)
# MPS can handle multiple tasks, but limit to avoid memory issues
# For Neural Engine, 4-8 workers is optimal
celery -A app.worker.celery_app worker \
    --loglevel=info \
    --queues=ocr_tasks \
    --concurrency=6 \
    --prefetch-multiplier=1 \
    --max-tasks-per-child=50

