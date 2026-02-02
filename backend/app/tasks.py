from celery import Celery
from .config import settings

worker = Celery('worker', broker=settings.redis_url, backend=settings.redis_url)


@worker.task
def notify_admin_new_user(user_id: int, email: str):
    # Placeholder: in real deploy send email/notification
    print(f'Notify admin: new user {email} (id={user_id})')
