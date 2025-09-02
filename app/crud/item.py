from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import List, Optional

# Исправлено: импортируем модель Item из models, а не схему из schemas
from app.models import Item
from app.schemas import ItemCreate, ItemUpdate

async def get_item(db: AsyncSession, item_id: int) -> Optional[Item]:
    """Получает элемент по ID с owner"""
    stmt = select(Item).where(Item.id == item_id).options(selectinload(Item.owner))
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def get_items(
    db: AsyncSession, 
    skip: int = 0, 
    limit: int = 100
) -> List[Item]:
    """Получает список элементов"""
    stmt = select(Item).offset(skip).limit(limit).options(selectinload(Item.owner))
    result = await db.execute(stmt)
    return result.scalars().all()

async def get_user_items(
    db: AsyncSession, 
    user_id: int
) -> List[Item]:
    """Получает элементы пользователя"""
    stmt = select(Item).where(Item.owner_id == user_id)
    result = await db.execute(stmt)
    return result.scalars().all()

async def create_item(
    db: AsyncSession,
    item_data: ItemCreate,
    user_id: int
) -> Item:
    """Создает новый элемент"""
    item = Item(
        title=item_data.title,
        description=item_data.description,
        owner_id=user_id,
        price=item_data.price # Include price
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)

    return item

async def update_item(
    db: AsyncSession,
    item_id: int,
    item_data: ItemUpdate
) -> Optional[Item]:
    """Обновляет элемент"""
    item = await get_item(db, item_id)
    if not item:
        return None

    update_data = item_data.model_dump(exclude_unset=True, exclude_none=True)

    stmt = (
        update(Item)
        .where(Item.id == item_id)
        .values(**update_data)
        .returning(Item)
    )

    result = await db.execute(stmt)
    await db.commit()

    return result.scalar_one()

async def delete_item(db: AsyncSession, item_id: int) -> bool:
    """Удаляет элемент"""
    item = await get_item(db, item_id)
    if not item:
        return False
    
    await db.delete(item)
    await db.commit()
    
    return True