from typing import List
import bcrypt
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models import User
from app.schemas import UserCreate, UserUpdate


def hash_password(password: str)-> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode(), salt)
    return hashed.decode()

async def get_user(db: AsyncSession, user_id: int)-> User:
    stm = select(User).where(User.id == user_id).options(selectinload(User.items))
    result = await db.execute(stm)
    return result.scalar_one_or_none()

async def get_user_by_email(db:AsyncSession, email: str) -> User:
    stm = select(User).where(User.email == email)
    result = await db.execute(stm)
    return result.scalar_one_or_none()


async def get_users(db: AsyncSession, skip:int = 0, limit: int = 0) -> List[User]:
    stm = select(User).offset(skip).limit(limit)
    result = await db.execute(stm)
    return result.scalars().all()


async def create_user(db: AsyncSession, user_data: UserCreate) -> User:
    # Проверяем, существует ли пользователь с таким email
    if await get_user_by_email(db, user_data.email):
        raise ValueError('Пользователь уже существует')
    
    # Хэшируем пароль
    hashed_password = hash_password(user_data.password)

    # Создаем объект пользователя
    user = User(
        email=user_data.email,
        full_name=user_data.full_name,
        hashed_password=hashed_password
    )
    
    # Добавляем в сессию
    db.add(user)
    
    # Коммитим изменения
    await db.commit()
    
    # ОБЯЗАТЕЛЬНО: обновляем объект из базы данных, чтобы получить сгенерированные значения
    await db.refresh(user)
    
    return user


async def update_user(db: AsyncSession, user_id: int, user_data: UserUpdate) -> User:
    user = await get_user(db, user_id)
    if not user:
        return None
    update_data = user_data.model_dump(exclude_unset=True, exclude_none=True)
    if 'password' in update_data:
        update_data['hashed_password'] = hash_password(update_data.pop('password'))

    stm = update(User).where(User.id == user_id).values(**update_data).returning(User)
    result = await db.execute(stm)
    await db.commit()
    return result.scalar_one()


async def delete_user(db: AsyncSession, user_id: int) -> bool:
    user = await get_user(db, user_id)
    if not user:
        return False
    await db.delete(user)
    await db.commit()
    return True