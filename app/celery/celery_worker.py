
from .celery_app import celery_app

# Import all tasks so they are registered with Celery
from app.tasks import bpm_tasks, cleanup_tasks

if __name__ == '__main__':
    celery_app.start()