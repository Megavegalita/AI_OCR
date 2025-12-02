"""Integration tests for task queue management."""

import pytest

from app.worker.utils import cancel_task, get_queue_status, get_task_status, get_worker_status


def test_get_task_status_invalid():
    """Test getting status for invalid task ID."""
    status = get_task_status("invalid-task-id")
    assert status["status"] == "UNKNOWN" or status["status"] == "PENDING"
    assert "task_id" in status


def test_get_queue_status():
    """Test getting queue status."""
    status = get_queue_status()
    assert "active_tasks" in status
    assert "scheduled_tasks" in status
    assert "reserved_tasks" in status
    assert "queue_stats" in status
    assert "workers" in status
    assert isinstance(status["active_tasks"], int)
    assert isinstance(status["scheduled_tasks"], int)
    assert isinstance(status["reserved_tasks"], int)


def test_get_worker_status():
    """Test getting worker status."""
    status = get_worker_status()
    assert "workers" in status
    assert "total_workers" in status
    assert "online_workers" in status
    assert isinstance(status["total_workers"], int)
    assert isinstance(status["online_workers"], int)


def test_cancel_task_invalid():
    """Test canceling invalid task."""
    # Should not raise exception
    result = cancel_task("invalid-task-id")
    assert isinstance(result, bool)

