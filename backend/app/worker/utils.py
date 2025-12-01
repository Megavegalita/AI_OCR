"""Worker utilities."""

import logging
from typing import Any

from celery.result import AsyncResult
from celery.states import FAILURE, PENDING, RETRY, REVOKED, STARTED, SUCCESS
from minio import Minio

from app.config import get_settings
from app.worker.celery_app import celery_app

logger = logging.getLogger(__name__)
settings = get_settings()


def get_task_status(task_id: str) -> dict[str, Any]:
    """
    Get task status.

    Args:
        task_id: Celery task ID

    Returns:
        Dictionary với task status
    """
    try:
        result = AsyncResult(task_id, app=celery_app)

        status_info = {
            "task_id": task_id,
            "status": result.state,
            "ready": result.ready(),
            "successful": result.successful() if result.ready() else None,
            "failed": result.failed() if result.ready() else None,
        }

        if result.ready():
            if result.successful():
                status_info["result"] = result.result
            elif result.failed():
                status_info["error"] = str(result.info)
                status_info["traceback"] = result.traceback

        return status_info

    except Exception as e:
        logger.error(f"Failed to get task status: {e}")
        return {
            "task_id": task_id,
            "status": "UNKNOWN",
            "error": str(e),
        }


def cancel_task(task_id: str) -> bool:
    """
    Cancel a task.

    Args:
        task_id: Celery task ID

    Returns:
        True if cancelled, False otherwise
    """
    try:
        celery_app.control.revoke(task_id, terminate=True)
        return True
    except Exception as e:
        logger.error(f"Failed to cancel task {task_id}: {e}")
        return False


def get_queue_status() -> dict[str, Any]:
    """
    Get queue status.

    Returns:
        Dictionary với queue status
    """
    try:
        inspect = celery_app.control.inspect()

        # Get active tasks
        active_tasks = inspect.active() or {}
        scheduled_tasks = inspect.scheduled() or {}
        reserved_tasks = inspect.reserved() or {}

        # Count tasks by queue
        queue_stats = {}
        for worker_name, tasks in active_tasks.items():
            for task in tasks:
                queue = task.get("delivery_info", {}).get("routing_key", "unknown")
                queue_stats[queue] = queue_stats.get(queue, 0) + 1

        return {
            "active_tasks": sum(len(tasks) for tasks in active_tasks.values()),
            "scheduled_tasks": sum(len(tasks) for tasks in scheduled_tasks.values()),
            "reserved_tasks": sum(len(tasks) for tasks in reserved_tasks.values()),
            "queue_stats": queue_stats,
            "workers": list(active_tasks.keys()),
        }

    except Exception as e:
        logger.error(f"Failed to get queue status: {e}")
        return {
            "error": str(e),
            "active_tasks": 0,
            "scheduled_tasks": 0,
            "reserved_tasks": 0,
            "queue_stats": {},
            "workers": [],
        }


def get_worker_status() -> dict[str, Any]:
    """
    Get worker status.

    Returns:
        Dictionary với worker status
    """
    try:
        inspect = celery_app.control.inspect()

        # Get worker stats
        stats = inspect.stats() or {}
        active = inspect.active() or {}
        registered = inspect.registered() or {}

        worker_status = {}
        for worker_name in stats.keys():
            worker_status[worker_name] = {
                "status": "ONLINE",
                "active_tasks": len(active.get(worker_name, [])),
                "registered_tasks": len(registered.get(worker_name, [])),
                "stats": stats.get(worker_name, {}),
            }

        return {
            "workers": worker_status,
            "total_workers": len(worker_status),
            "online_workers": len([w for w in worker_status.values() if w["status"] == "ONLINE"]),
        }

    except Exception as e:
        logger.error(f"Failed to get worker status: {e}")
        return {
            "error": str(e),
            "workers": {},
            "total_workers": 0,
            "online_workers": 0,
        }


def get_minio_client_sync() -> Minio:
    """Get a synchronous MinIO client instance for worker tasks."""
    return Minio(
        endpoint=settings.minio_endpoint,
        access_key=settings.minio_access_key,
        secret_key=settings.minio_secret_key,
        secure=settings.minio_secure,
    )

