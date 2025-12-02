"""Celery application configuration."""

import logging

from celery import Celery

from app.worker import config

logger = logging.getLogger(__name__)

# Create Celery app
celery_app = Celery(
    "ai_ocr_worker",
    broker=config.CELERY_BROKER_URL,
    backend=config.CELERY_RESULT_BACKEND,
)

# Update configuration
celery_app.conf.update(
    task_serializer=config.CELERY_TASK_SERIALIZER,
    result_serializer=config.CELERY_RESULT_SERIALIZER,
    accept_content=config.CELERY_ACCEPT_CONTENT,
    task_acks_late=config.CELERY_TASK_ACKS_LATE,
    worker_prefetch_multiplier=config.CELERY_WORKER_PREFETCH_MULTIPLIER,
    task_reject_on_worker_lost=config.CELERY_TASK_REJECT_ON_WORKER_LOST,
    task_time_limit=config.CELERY_TASK_TIME_LIMIT,
    task_soft_time_limit=config.CELERY_TASK_SOFT_TIME_LIMIT,
    task_default_retry_delay=config.CELERY_TASK_DEFAULT_RETRY_DELAY,
    task_max_retries=config.CELERY_TASK_MAX_RETRIES,
    result_expires=config.CELERY_RESULT_EXPIRES,
    result_extended=config.CELERY_RESULT_EXTENDED,
    worker_concurrency=config.CELERY_WORKER_CONCURRENCY,
    worker_max_tasks_per_child=config.CELERY_WORKER_MAX_TASKS_PER_CHILD,
    task_routes=config.CELERY_TASK_ROUTES,
    task_default_priority=config.CELERY_TASK_DEFAULT_PRIORITY,
    task_default_queue=config.CELERY_TASK_DEFAULT_QUEUE,
)

# Auto-discover tasks
celery_app.autodiscover_tasks(["app.worker"])

logger.info("Celery application configured successfully")

