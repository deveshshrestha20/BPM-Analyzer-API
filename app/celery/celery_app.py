from celery import Celery
from app.config import settings

celery_app = Celery(
    'tasks',
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    #Task Settings
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone= "UTC",
    enable_utc=True,

    task_acks_late=True,
    task_reject_on_worker_lost=True,
    worker_prefetch_multiplier=1,  # Process one task at a time
    result_expires=3600,
    result_extended=True,

    task_time_limit=600,
    task_soft_time_limit=540,

    task_default_retry_delay=60,
    task_max_retries=3,

    worker_max_tasks_per_child=50,
    worker_disable_rate_limits=False,

    task_track_started=True,
    task_send_sent_event=True,

)

celery_app.autodiscover_tasks(['app.tasks'])


