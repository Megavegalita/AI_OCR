"""Unit tests for worker utilities."""

import pytest

from app.worker.utils import get_queue_status, get_task_status, get_worker_status


def test_get_task_status_structure():
    """Test task status structure."""
    # Test với invalid task ID (should return proper structure)
    status = get_task_status("test-task-id-12345")
    assert "task_id" in status
    assert "status" in status
    assert "ready" in status


def test_get_queue_status_structure():
    """Test queue status structure."""
    status = get_queue_status()
    assert isinstance(status, dict)
    assert "active_tasks" in status
    assert "scheduled_tasks" in status
    assert "reserved_tasks" in status
    assert "queue_stats" in status
    assert "workers" in status


def test_get_worker_status_structure():
    """Test worker status structure."""
    status = get_worker_status()
    assert isinstance(status, dict)
    assert "workers" in status
    assert "total_workers" in status
    assert "online_workers" in status

