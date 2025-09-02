from app.celery_app import celery_app
from app.services.email_services import send_email, WELCOME_EMAIL_TEMPLATE, ORDER_CONFIRMATION_TEMPLATE

from app.core.config import app_settings


@celery_app.task
def send_welcome_email(email_to: str, user_name: str):
    """Отправка приветственного письма после регистрации"""
    success = send_email(
        email_to=email_to,
        subject=app_settings.EMAIL_WELCOME_SUBJECT,
        html_template=WELCOME_EMAIL_TEMPLATE,
        environment={
            "user_name": user_name,
            "app_name": app_settings.APP_NAME
        }
    )
    # Возвращаем простой результат, а не корутину
    return {"status": "success" if success else "failed", "email": email_to}

@celery_app.task
def send_order_confirmation_email(
    email_to: str, 
    user_name: str, 
    order_id: int, 
    total_amount: float, 
    status: str,
    items: list
):
    """Отправка подтверждения заказа"""
    success = send_email(
        email_to=email_to,
        subject=app_settings.EMAIL_ORDER_CONFIRMATION_SUBJECT.format(order_id=order_id),
        html_template=ORDER_CONFIRMATION_TEMPLATE,
        environment={
            "user_name": user_name,
            "order_id": order_id,
            "total_amount": total_amount,
            "status": status,
            "items": items,
            "app_name": app_settings.APP_NAME
        }
    )
    # Возвращаем простой результат
    return {"status": "success" if success else "failed", "email": email_to, "order_id": order_id}