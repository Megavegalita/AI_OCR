"""Integration tests for Celery tasks."""

import pytest
from celery import Celery
from celery.result import AsyncResult

from app.worker.celery_app import celery_app


@pytest.fixture
def celery_app_instance():
    """Get Celery app instance."""
    return celery_app


def test_celery_app_initialization(celery_app_instance):
    """Test Celery app initialization."""
    assert celery_app_instance is not None
    assert isinstance(celery_app_instance, Celery)
    assert celery_app_instance.main == "ai_ocr_worker"


def test_celery_app_configuration(celery_app_instance):
    """Test Celery app configuration."""
    assert celery_app_instance.conf.broker_url is not None
    assert celery_app_instance.conf.result_backend is not None
    assert celery_app_instance.conf.task_serializer == "json"
    assert celery_app_instance.conf.result_serializer == "json"


def test_task_routes(celery_app_instance):
    """Test task routes configuration."""
    routes = celery_app_instance.conf.task_routes
    assert "app.worker.tasks.process_ocr_task" in routes
    assert "app.worker.tasks.process_llm_extraction_task" in routes
    assert routes["app.worker.tasks.process_ocr_task"]["queue"] == "ocr_tasks"
    assert routes["app.worker.tasks.process_llm_extraction_task"]["queue"] == "ai_extraction"


def test_task_registration(celery_app_instance):
    """Test that tasks are registered."""
    registered_tasks = celery_app_instance.tasks.keys()
    assert "app.worker.tasks.process_ocr_task" in registered_tasks
    assert "app.worker.tasks.process_llm_extraction_task" in registered_tasks
    assert "app.worker.tasks.process_invoice_pipeline" in registered_tasks

