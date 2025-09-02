from typing import List, Optional
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models import Order, OrderItem, User, Item # Import all necessary models
from app.schemas import OrderCreate, OrderUpdate, OrderItemCreate
from decimal import Decimal

async def get_order(db: AsyncSession, order_id: int) -> Optional[Order]:
    """Получает заказ по ID."""
    stmt = select(Order).where(Order.id == order_id).options(selectinload(Order.order_items))
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def get_orders(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Order]:
    """Получает список заказов."""
    stmt = select(Order).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()

# app/crud/order.py
async def create_order(db: AsyncSession, order_data: OrderCreate) -> Order:
    """Создает новый заказ."""
    from sqlalchemy.exc import SQLAlchemyError
    
    try:
        user = await db.get(User, order_data.user_id)
        if not user:
            raise ValueError("User not found")

        order = Order(user_id=order_data.user_id, total_amount=0)
        db.add(order)
        await db.flush()

        total_amount = Decimal('0.00')
        for item_data in order_data.order_items:
            item = await db.get(Item, item_data.item_id)
            if not item:
                raise ValueError(f"Item with id {item_data.item_id} not found")
            
            if not hasattr(item, 'price') or item.price is None:
                raise ValueError(f"Item {item.id} has no price set")
            
            if item.price <= Decimal('0'):
                raise ValueError(f"Item {item.id} has invalid price: {item.price}")

            order_item = OrderItem(
                order_id=order.id,
                item_id=item_data.item_id,
                quantity=item_data.quantity,
                price=item.price
            )
            db.add(order_item)
            total_amount += order_item.price * item_data.quantity

        order.total_amount = total_amount
        await db.commit()
        await db.refresh(order)
        return order
        
    except SQLAlchemyError as e:
        await db.rollback()
        raise ValueError(f"Database error: {str(e)}")

async def update_order(db: AsyncSession, order_id: int, order_data: OrderUpdate) -> Optional[Order]:
    """Обновляет заказ."""
    order = await get_order(db, order_id)
    if not order:
        return None

    update_data = order_data.model_dump(exclude_unset=True, exclude_none=True)

    stmt = (
        update(Order)
        .where(Order.id == order_id)
        .values(**update_data)
        .returning(Order)
    )
    result = await db.execute(stmt)
    await db.commit()
    return result.scalar_one()

async def delete_order(db: AsyncSession, order_id: int) -> bool:
    """Удаляет заказ."""
    order = await get_order(db, order_id)
    if not order:
        return False
    await db.delete(order)
    await db.commit()
    return True

# CRUD for OrderItems
async def get_order_item(db: AsyncSession, order_item_id: int) -> Optional[OrderItem]:
    """Получает элемент заказа по ID."""
    return await db.get(OrderItem, order_item_id)

async def update_order_item(db: AsyncSession, order_item_id: int, quantity: int) -> Optional[OrderItem]:
    """Обновляет количество товара в заказе."""
    order_item = await get_order_item(db, order_item_id)
    if not order_item:
        return None

    order_item.quantity = quantity
    await db.commit()
    await db.refresh(order_item)
    return order_item

async def delete_order_item(db: AsyncSession, order_item_id: int) -> bool:
    """Удаляет элемент заказа."""
    order_item = await get_order_item(db, order_item_id)
    if not order_item:
        return False
    await db.delete(order_item)
    await db.commit()
    return True
