#!/bin/bash
# Test script for Celery workers

set -e

echo "=== Celery Workers Runtime Test ==="
echo ""

# Check services
echo "1. Checking services..."
docker-compose ps db redis minio --format "{{.Service}}: {{.Status}}" | grep -E "Up|healthy" || echo "⚠️  Some services not running"

echo ""
echo "2. Testing Redis connection..."
docker-compose exec -T redis redis-cli PING && echo "✅ Redis connected" || echo "❌ Redis not connected"

echo ""
echo "3. Testing database connection..."
docker-compose exec -T db psql -U postgres -d ai_ocr -c "SELECT 1;" > /dev/null 2>&1 && echo "✅ Database connected" || echo "❌ Database not connected"

echo ""
echo "4. Checking worker containers..."
if docker-compose ps worker-ocr worker-ai --format "{{.Service}}: {{.Status}}" | grep -q "Up"; then
    echo "✅ Workers running"
    
    echo ""
    echo "5. Testing worker connection..."
    docker-compose exec -T worker-ocr celery -A app.worker.celery_app inspect active 2>&1 | head -10 || echo "⚠️  Cannot inspect workers"
    
    echo ""
    echo "6. Testing task registration..."
    docker-compose exec -T worker-ocr celery -A app.worker.celery_app inspect registered 2>&1 | grep -E "app.worker.tasks" | head -5 || echo "⚠️  Cannot get registered tasks"
    
    echo ""
    echo "7. Testing worker stats..."
    docker-compose exec -T worker-ocr celery -A app.worker.celery_app inspect stats 2>&1 | head -20 || echo "⚠️  Cannot get worker stats"
else
    echo "⚠️  Workers not running. Build và start workers first:"
    echo "   docker-compose build worker-ocr worker-ai"
    echo "   docker-compose up -d worker-ocr worker-ai"
fi

echo ""
echo "=== Test Complete ==="

