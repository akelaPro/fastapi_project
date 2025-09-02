import json
from typing import ClassVar
from pydantic import EmailStr, Field, RedisDsn, field_validator
from pydantic_settings import BaseSettings

class DatabaseSettings(BaseSettings):  # Исправляем на DatabaseSettings (множественное число)
    DB_HOST: str = Field(default='localhost', description='database host')
    DB_PORT: int = Field(default=5432, description='database port')
    DB_NAME: str = Field(default='fastapi1_db', description='database name')
    DB_USER: str = Field(default='fastapi1_user', description='database user')
    DB_PASSWORD: str = Field(default='new_password', description='database password')

    DB_URL_ASYNC: str | None = Field(default=None, description="Async database URL")
    DB_URL_SYNC: str | None = Field(default=None, description="Sync database URL")

    # Убираем ClassVar - правильно!
    _async_url: str | None = None
    _sync_url: str | None = None

    class Config:
        env_file = '.env'
        case_sensitive = False
        extra = 'ignore'

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._generate_urls()

    def _generate_urls(self):
        """Генерирует URL для подключения к базе данных"""
        if not self.DB_URL_ASYNC:
            self._async_url = (
                f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}"
                f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            )
        else:
            self._async_url = self.DB_URL_ASYNC
        
        if not self.DB_URL_SYNC:
            self._sync_url = (
                f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}"
                f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            )
        else:
            self._sync_url = self.DB_URL_SYNC
    
    @property
    def async_url(self) -> str:
        """Возвращает асинхронный URL для подключения"""
        if self._async_url is None:
            self._generate_urls()
        return self._async_url
    
    @property
    def sync_url(self) -> str:  # Добавляем sync_url property
        """Возвращает синхронный URL для подключения"""
        if self._sync_url is None:
            self._generate_urls()
        return self._sync_url
    
    @property
    def DB_ASYNC_URL(self) -> str:
        return self.async_url
    
    @property
    def DB_SYNC_URL(self) -> str:
        return self.sync_url

class AppSettings(BaseSettings):
    APP_NAME: str = Field(default='FastApi app', description='Application name')
    DEBUG: bool = Field(default=False, description='Debug mode')  # Исправляем на bool False
    ENVIRONMENT: str = Field(default='development', description='Environment')  # Исправляем на development
    HOST: str = Field(default='0.0.0.0', description='Host to bind')
    PORT: int = Field(default=8000, description='Port to bind')


    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"


    SMTP_HOST: str = 'smtp.gmail.com'
    SMTP_PORT: int = 587
    SMTP_USER: str
    SMTP_PASSWORD: str
    EMAILS_FROM_EMAIL: EmailStr 
    EMAILS_FROM_NAME: str = APP_NAME


    EMAIL_WELCOME_SUBJECT: str = "Добро пожаловать в наш сервис!"
    EMAIL_ORDER_CONFIRMATION_SUBJECT: str = "Подтверждение заказа #{order_id}"


    CORS_ORIGINS: list[str] = Field(
        default=['http://localhost:3000', 'http://localhost:8000'],
        description='CORS origins'
    )

    @field_validator('CORS_ORIGINS', mode='before')
    @classmethod
    def parse_cors_origins(cls, v):  # Исправляем опечатку в названии метода
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return v.split(',')
        return v
    
    class Config:
        env_file = '.env'
        extra = 'ignore'




class AuthSetting(BaseSettings):
    SECRET_KEY: str = Field(
        default='your-super-secret-key-change-in-production-12345',
        description='JWT secret key'
    )
    ALGORITM: str = Field(
        default='HS256', description='JWT algoritm',
    )

    ACCSESS_TOKEN_EXPIRIE_MINUTES: int = Field(
        default=30,
        description='accsess token expiries'
    )

    REFRESH_TOKEN_EXPIRIE_DAY: int = Field(
        default=7,
        description='refresh token expiries'
    )

    class Config():
        env_file = '.env'
        extra = 'ignore'



# Создаем экземпляры настроек
db_settings = DatabaseSettings()  # Исправляем на DatabaseSettings
app_settings = AppSettings()
auth_setting = AuthSetting()