from celery import Celery
from app.core.config import app_settings


celery_app = Celery(
    'worker',
    broker=app_settings.CELERY_BROKER_URL,
    backend=app_settings.CELERY_RESULT_BACKEND,
    include=['app.tasks.email_tasks']
)

celery_app.conf.update(
    task_track_started=True,
    task_serializer='json',
    result_serializer='json',
    accept_content=['json']

)


if __name__ == '__main__':
    celery_app.start()