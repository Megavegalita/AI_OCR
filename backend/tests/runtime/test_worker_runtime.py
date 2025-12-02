"""Runtime tests for Celery workers."""

import pytest
import time
from uuid import uuid4

from app.worker.celery_app import celery_app
from app.worker.tasks import process_ocr_task, process_llm_extraction_task, process_invoice_pipeline
from app.worker.utils import get_task_status, get_queue_status, get_worker_status


@pytest.mark.integration
def test_worker_connection():
    """Test worker connection to Redis."""
    inspect = celery_app.control.inspect()
    stats = inspect.stats()
    
    assert stats is not None, "Workers should be connected"
    assert len(stats) > 0, "At least one worker should be running"
    
    print(f"✅ Found {len(stats)} worker(s) connected")


@pytest.mark.integration
def test_task_registration():
    """Test that tasks are registered."""
    inspect = celery_app.control.inspect()
    registered = inspect.registered()
    
    assert registered is not None, "Should get registered tasks"
    
    # Check if any worker has our tasks
    all_tasks = []
    for worker_tasks in registered.values():
        all_tasks.extend(worker_tasks)
    
    assert "app.worker.tasks.process_ocr_task" in all_tasks, "OCR task should be registered"
    assert "app.worker.tasks.process_llm_extraction_task" in all_tasks, "LLM task should be registered"
    assert "app.worker.tasks.process_invoice_pipeline" in all_tasks, "Pipeline task should be registered"
    
    print(f"✅ All tasks registered: {len([t for t in all_tasks if 'app.worker.tasks' in t])} tasks")


@pytest.mark.integration
def test_queue_status():
    """Test queue status utility."""
    status = get_queue_status()
    
    assert "active_tasks" in status
    assert "scheduled_tasks" in status
    assert "reserved_tasks" in status
    assert "queue_stats" in status
    assert "workers" in status
    
    print(f"✅ Queue status: {status['active_tasks']} active, {status['scheduled_tasks']} scheduled")


@pytest.mark.integration
def test_worker_status():
    """Test worker status utility."""
    status = get_worker_status()
    
    assert "workers" in status
    assert "total_workers" in status
    assert "online_workers" in status
    
    assert status["total_workers"] > 0, "Should have at least one worker"
    
    print(f"✅ Worker status: {status['total_workers']} total, {status['online_workers']} online")


@pytest.mark.integration
def test_task_status_invalid():
    """Test task status với invalid task ID."""
    status = get_task_status("invalid-task-id-12345")
    
    assert "task_id" in status
    assert "status" in status
    
    print(f"✅ Invalid task status handled: {status['status']}")


@pytest.mark.integration
def test_celery_app_configuration():
    """Test Celery app configuration."""
    assert celery_app.conf.broker_url is not None, "Broker URL should be configured"
    assert celery_app.conf.result_backend is not None, "Result backend should be configured"
    assert celery_app.conf.task_serializer == "json", "Task serializer should be JSON"
    
    print(f"✅ Celery app configured: broker={celery_app.conf.broker_url[:30]}...")


@pytest.mark.integration
def test_task_routes():
    """Test task routes configuration."""
    routes = celery_app.conf.task_routes
    
    assert "app.worker.tasks.process_ocr_task" in routes
    assert routes["app.worker.tasks.process_ocr_task"]["queue"] == "ocr_tasks"
    
    assert "app.worker.tasks.process_llm_extraction_task" in routes
    assert routes["app.worker.tasks.process_llm_extraction_task"]["queue"] == "ai_extraction"
    
    print("✅ Task routes configured correctly")


if __name__ == "__main__":
    print("Running runtime tests for Celery workers...")
    print("=" * 60)
    
    # Run tests manually
    try:
        test_worker_connection()
        test_task_registration()
        test_queue_status()
        test_worker_status()
        test_task_status_invalid()
        test_celery_app_configuration()
        test_task_routes()
        
        print("=" * 60)
        print("✅ All runtime tests passed!")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

