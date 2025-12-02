#!/bin/bash
# Automated backend testing script với invoice image

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
INVOICE_IMAGE="$PROJECT_ROOT/resources/img/image.png"

echo "=== Backend Automation Test ==="
echo ""

# Check if invoice image exists
if [ ! -f "$INVOICE_IMAGE" ]; then
    echo "❌ Invoice image not found: $INVOICE_IMAGE"
    exit 1
fi

echo "✅ Invoice image found: $INVOICE_IMAGE"
echo ""

# Check services
echo "1. Checking services..."
cd "$PROJECT_ROOT"
docker-compose ps db redis minio --format "{{.Service}}: {{.Status}}" | grep -E "Up|healthy" || echo "⚠️  Some services not running"

echo ""
echo "2. Testing API endpoints..."

# Start API if not running
if ! docker-compose ps api --format "{{.Status}}" | grep -q "Up"; then
    echo "Starting API..."
    docker-compose up -d api
    sleep 5
fi

API_URL="http://localhost:8000"

# Test health endpoint
echo "  - Health check..."
curl -s "$API_URL/api/v1/health" | jq -r '.status' || echo "⚠️  Health check failed"

# Test system info
echo "  - System info..."
curl -s "$API_URL/api/v1/system/info" | jq -r '.app_name' || echo "⚠️  System info failed"

# Upload invoice
echo ""
echo "3. Uploading invoice image..."
UPLOAD_RESPONSE=$(curl -s -X POST \
    -F "file=@$INVOICE_IMAGE" \
    "$API_URL/api/v1/invoices/upload")

INVOICE_ID=$(echo "$UPLOAD_RESPONSE" | jq -r '.id // empty')

if [ -z "$INVOICE_ID" ] || [ "$INVOICE_ID" == "null" ]; then
    echo "❌ Upload failed:"
    echo "$UPLOAD_RESPONSE" | jq '.' || echo "$UPLOAD_RESPONSE"
    exit 1
fi

echo "✅ Invoice uploaded: $INVOICE_ID"

# Get invoice
echo ""
echo "4. Getting invoice..."
INVOICE_RESPONSE=$(curl -s "$API_URL/api/v1/invoices/$INVOICE_ID")
INVOICE_STATUS=$(echo "$INVOICE_RESPONSE" | jq -r '.status // empty')
echo "✅ Invoice status: $INVOICE_STATUS"

# Queue OCR task
echo ""
echo "5. Queueing OCR task..."
OCR_TASK_RESPONSE=$(curl -s -X POST "$API_URL/api/v1/tasks/invoices/$INVOICE_ID/process-ocr")
OCR_TASK_ID=$(echo "$OCR_TASK_RESPONSE" | jq -r '.task_id // empty')

if [ -n "$OCR_TASK_ID" ] && [ "$OCR_TASK_ID" != "null" ]; then
    echo "✅ OCR task queued: $OCR_TASK_ID"
    
    # Check task status
    echo ""
    echo "6. Checking task status..."
    sleep 2
    TASK_STATUS_RESPONSE=$(curl -s "$API_URL/api/v1/tasks/$OCR_TASK_ID")
    TASK_STATUS=$(echo "$TASK_STATUS_RESPONSE" | jq -r '.status // empty')
    echo "✅ Task status: $TASK_STATUS"
else
    echo "⚠️  OCR task queuing failed"
fi

# Check queue status
echo ""
echo "7. Checking queue status..."
QUEUE_STATUS=$(curl -s "$API_URL/api/v1/tasks/queue/status")
ACTIVE_TASKS=$(echo "$QUEUE_STATUS" | jq -r '.active_tasks // 0')
echo "✅ Active tasks: $ACTIVE_TASKS"

# Check worker status
echo ""
echo "8. Checking worker status..."
WORKER_STATUS=$(curl -s "$API_URL/api/v1/tasks/workers/status")
TOTAL_WORKERS=$(echo "$WORKER_STATUS" | jq -r '.total_workers // 0')
echo "✅ Total workers: $TOTAL_WORKERS"

echo ""
echo "=== Test Complete ==="
echo ""
echo "Summary:"
echo "  - Invoice ID: $INVOICE_ID"
echo "  - Invoice Status: $INVOICE_STATUS"
if [ -n "$OCR_TASK_ID" ] && [ "$OCR_TASK_ID" != "null" ]; then
    echo "  - OCR Task ID: $OCR_TASK_ID"
    echo "  - Task Status: $TASK_STATUS"
fi
echo "  - Active Tasks: $ACTIVE_TASKS"
echo "  - Total Workers: $TOTAL_WORKERS"

