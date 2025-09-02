from typing import Annotated
from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.core.config import db_settings


from app.models import Base

async_engine = create_async_engine(
    db_settings.async_url, echo=True, future=True
)

sync_engine = create_engine(db_settings._sync_url, echo=True, future=True)

AsyncSessionLocal = async_sessionmaker(bind=async_engine,
expire_on_commit=False, autoflush=False, autocommit=False
                                       
)


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()

        except Exception:
            await session.rollback()
            raise

        finally:
            await session.close()


DatabaseSession = Annotated[AsyncSession, Depends(get_db)]

async def create_tables():
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)