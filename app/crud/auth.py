from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta, timezone
from app.core.config import auth_setting
from app.core.security import verify_password
from app.models import RefreshToken, User

async def authenticate_user(db: AsyncSession, email:str, password: str) -> User:
    stmt= select(User).where(User.email == email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        return None
    
    if not verify_password(password, user.hashed_password):
        return None
    return user


async def create_refresh_token_db(db: AsyncSession, user_id: int, token: str) -> RefreshToken:
    # ✅ Сначала создаем токен, потом чистим старые в отдельной транзакции
    expires_at = datetime.utcnow() + timedelta(days=auth_setting.REFRESH_TOKEN_EXPIRIE_DAY)
    refresh_token = RefreshToken(
        token=token,
        user_id=user_id,
        expires_at=expires_at
    )
    
    db.add(refresh_token)
    await db.flush()  # ✅ Получаем ID без commit
    
    # ✅ Теперь чистим старые токены в той же транзакции
    await clean_old_tokens(db, user_id)
    
    await db.commit()  # ✅ Один commit в конце
    await db.refresh(refresh_token)  # ✅ Теперь refresh работает

    return refresh_token

async def get_refresh_token(db: AsyncSession, token: str) -> RefreshToken:
    stmt = select(RefreshToken).where(RefreshToken.token == token)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def revoke_refresh_token(db:AsyncSession, token: str) -> bool:
    refresh_token = await get_refresh_token(db, token)

    if not refresh_token:
        return False
    
    await db.delete(refresh_token)

    await db.commit()

    return True

async def clean_old_tokens(db: AsyncSession, user_id: int):
    """Удаляет старые токены без commit"""
    current_time = datetime.utcnow()
    stmt = delete(RefreshToken).where(
        RefreshToken.user_id == user_id,
        RefreshToken.expires_at < current_time
    )
    await db.execute(stmt)