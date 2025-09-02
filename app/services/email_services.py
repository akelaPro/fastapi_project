# app/services/email_service.py
import emails
from emails.template import JinjaTemplate
from app.core.config import app_settings

def send_email(
    email_to: str,
    subject: str = "",
    html_template: str = "",
    environment: dict = {}
) -> bool:
    """Отправка email с использованием Jinja2 шаблонов (синхронная версия)"""
    
    template_str = JinjaTemplate(html_template)
    
    message = emails.Message(
        subject=subject,
        html=template_str.render(**environment),
        mail_from=(app_settings.EMAILS_FROM_NAME, app_settings.EMAILS_FROM_EMAIL),
    )
    
    smtp_options = {
        "host": app_settings.SMTP_HOST,
        "port": app_settings.SMTP_PORT,
        "ssl": True if app_settings.SMTP_PORT == 465 else False,  # SSL для порта 465
        "tls": True if app_settings.SMTP_PORT == 587 else False,  # TLS для порта 587
        "user": app_settings.SMTP_USER,
        "password": app_settings.SMTP_PASSWORD,
    }
    
    try:
        response = message.send(to=email_to, smtp=smtp_options)
        print(f"Email sent to {email_to}. Status: {response.status_code}")
        return response.status_code == 250
    except Exception as e:
        print(f"Error sending email to {email_to}: {e}")
        return False

# HTML шаблоны
WELCOME_EMAIL_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Добро пожаловать!</title>
</head>
<body>
    <h2>Добро пожаловать, {{ user_name }}!</h2>
    <p>Спасибо за регистрацию в нашем сервисе.</p>
    <p>Мы рады приветствовать вас среди наших пользователей.</p>
    <br>
    <p>С уважением,<br>Команда {{ app_name }}</p>
</body>
</html>
"""

ORDER_CONFIRMATION_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Подтверждение заказа</title>
</head>
<body>
    <h2>Спасибо за ваш заказ, {{ user_name }}!</h2>
    <p>Номер вашего заказа: <strong>#{{ order_id }}</strong></p>
    <p>Общая сумма: <strong>{{ total_amount }} руб.</strong></p>
    <p>Статус: <strong>{{ status }}</strong></p>
    <br>
    <h3>Состав заказа:</h3>
    <ul>
    {% for item in items %}
        <li>{{ item.title }} - {{ item.quantity }} шт. x {{ item.price }} руб.</li>
    {% endfor %}
    </ul>
    <br>
    <p>С уважением,<br>Команда {{ app_name }}</p>
</body>
</html>
"""