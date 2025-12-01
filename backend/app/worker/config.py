"""Celery worker configuration."""

from app.config import get_settings

settings = get_settings()

# Celery Configuration
CELERY_BROKER_URL = settings.redis_url
CELERY_RESULT_BACKEND = settings.redis_url

# Task Serialization
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_ACCEPT_CONTENT = ["json"]

# Task Execution
CELERY_TASK_ACKS_LATE = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_REJECT_ON_WORKER_LOST = True

# Task Timeouts
CELERY_TASK_TIME_LIMIT = 600  # 10 minutes hard limit
CELERY_TASK_SOFT_TIME_LIMIT = 540  # 9 minutes soft limit

# Task Retry
CELERY_TASK_DEFAULT_RETRY_DELAY = 60  # 1 minute
CELERY_TASK_MAX_RETRIES = 3

# Result Backend
CELERY_RESULT_EXPIRES = 3600  # 1 hour
CELERY_RESULT_EXTENDED = True

# Worker Configuration
CELERY_WORKER_CONCURRENCY = 4
CELERY_WORKER_MAX_TASKS_PER_CHILD = 1000

# Task Routes
CELERY_TASK_ROUTES = {
    "app.worker.tasks.process_ocr_task": {"queue": "ocr_tasks"},
    "app.worker.tasks.process_llm_extraction_task": {"queue": "ai_extraction"},
    "app.worker.tasks.process_invoice_pipeline": {"queue": "ocr_tasks"},
}

# Task Priorities
CELERY_TASK_DEFAULT_PRIORITY = 5
CELERY_TASK_DEFAULT_QUEUE = "default"

