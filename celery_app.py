
"""Celery application for background document ingestion."""

from celery import Celery


celery = Celery(
    "enterprise_ingestion",

    broker="redis://localhost:6379/0",

    backend="redis://localhost:6379/1"
)


celery.conf.update(
    task_track_started=True,

    result_expires=3600,

    task_serializer="json",

    result_serializer="json",

    accept_content=["json"],

    timezone="UTC",

    enable_utc=True
)

# Import task modules so Celery registers their task definitions for workers.
celery.autodiscover_tasks(["loaders"])
