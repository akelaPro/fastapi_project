from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.database import DatabaseSession

router = APIRouter(prefix="/stats", tags=["stats"])

@router.get("/database")
async def get_database_statistics(db: DatabaseSession):
    """
    Get database statistics and health information.
    """
    # Получаем базовую статистику
    result = await db.execute(text("""
        SELECT 
            (SELECT count(*) FROM users) as user_count,
            (SELECT count(*) FROM items) as item_count,
            version() as postgres_version,
            current_database() as database_name,
            current_user as current_user
    """))
    
    stats = result.mappings().first()
    
    return {
        "stats": dict(stats) if stats else {},
        "status": "healthy",
        "timestamp": "2024-01-01T00:00:00"  # В реальном приложении используй datetime.now()
    }