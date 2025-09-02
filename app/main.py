from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import app_settings, db_settings
from app.database import get_db, async_engine, create_tables
from app.api import users_router,orders_router, items_router, stats_router, auth_router
from typing import AsyncGenerator

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Lifespan manager for application lifecycle"""
    # Startup
    print(f"🚀 Starting {app_settings.APP_NAME} in {app_settings.ENVIRONMENT} mode")
    print(f"📊 Database URL: {db_settings.async_url}")
    
    try:
        await create_tables()
        print("✅ Database tables created successfully!")
    except Exception as e:
        print(f"❌ Error creating database tables: {e}")
    
    yield  # App runs here
    
    # Shutdown
    await async_engine.dispose()
    print("✅ Database connection closed")

app = FastAPI(
    title=app_settings.APP_NAME,
    debug=app_settings.DEBUG,
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=app_settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем роутеры
app.include_router(users_router)
app.include_router(items_router)
app.include_router(stats_router)
app.include_router(orders_router)
app.include_router(auth_router)

@app.get("/")
async def root():
    return {
        "message": "Welcome to FastAPI Async Project",
        "app": app_settings.APP_NAME,
        "version": "1.0.0",
        "endpoints": {
            "users": "/users",
            "items": "/items", 
            "stats": "/stats",
            "docs": "/docs",
            "redoc": "/redoc"
        }
    }

@app.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    from sqlalchemy import text
    from datetime import datetime
    
    try:
        await db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"disconnected: {str(e)}"
    
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "database": db_status,
        "app": app_settings.APP_NAME
    }