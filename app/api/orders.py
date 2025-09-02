from typing import Annotated, List
from fastapi import APIRouter, HTTPException, Depends, status, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import DatabaseSession
from app import crud, schemas
from app.models import Order
from app.tasks.email_tasks import send_order_confirmation_email

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post(
    "/",
    response_model=schemas.Order,
    status_code=status.HTTP_201_CREATED,
    summary="Create new order",
    description="Create a new order with order items"
)
async def create_order(
    order: schemas.OrderCreate,
    db: DatabaseSession
):
    """
    Create a new order with order items.
    """
    try:
        new_order = await crud.create_order(db, order)

        user = await crud.get_user(db, new_order.user_id)
        if not user:

            raise HTTPException(status_code=404, detail='User not found')
        

        order_with_items = await crud.get_order(db, new_order.id)


        order_items_for_emails = []

        for item in order_with_items.order_items:
            order_items_for_emails.append({
                'title': item.item.title,
                'quantity': item.quantity,
                'price': int(item.price)
            })


        send_order_confirmation_email.delay(
            email_to=user.email,
            user_name=user.full_name,
            order_id=new_order.id,
            total_amount=new_order.total_amount,
            status=new_order.status,
            items=order_items_for_emails
        )

        return new_order

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get(
    "/",
    response_model=List[schemas.Order],
    summary="Get all orders",
    description="Get list of orders with pagination"
)
async def read_orders(
    db: DatabaseSession,
    skip: Annotated[int, Query(ge=0, description="Number of orders to skip")] = 0,
    limit: Annotated[int, Query(ge=1, le=100, description="Number of orders to return")] = 100,

):
    """
    Get list of orders.

    - **skip**: number of orders to skip (for pagination)
    - **limit**: number of orders to return (max 100)
    """
    return await crud.get_orders(db, skip=skip, limit=limit)

@router.get('/{order_id}', response_model=schemas.OrderWithItems,
            summary='Get order by id',
            description='Get order details'
)
async def read_order(order_id: Annotated[int, Path(ge=1, description='Order id')], db: DatabaseSession):
    order = await crud.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Order not found')
    return order

@router.put('/{order_id}', response_model=schemas.Order,
        summary='Update Order',
        description='Update order status'
)
async def update_order(order_id: Annotated[int, Path(ge=1, description='Order id')], order_data: schemas.OrderUpdate, db: DatabaseSession):
    order = await crud.update_order(db, order_id, order_data)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Order not found')
    return order

@router.delete('/{order_id}', status_code=status.HTTP_204_NO_CONTENT,
        summary='Delete Order',
        description='Delete order'
)
async def delete_order(order_id: Annotated[int, Path(ge=1, description='Order id')], db: DatabaseSession):
    success = await crud.delete_order(db, order_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Order not found')

# OrderItem endpoints
@router.put('/{order_id}/items/{order_item_id}', response_model=schemas.OrderItem,
            summary='Update Order Item',
            description='Update quantity of an order item')
async def update_order_item(order_id: int, order_item_id: int, quantity: int, db: DatabaseSession):
    order_item = await crud.update_order_item(db, order_item_id, quantity)
    if not order_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Order Item not found')
    return order_item

@router.delete('/{order_id}/items/{order_item_id}', status_code=status.HTTP_204_NO_CONTENT,
               summary='Delete Order Item',
               description='Delete an item from the order')
async def delete_order_item(order_id: int, order_item_id: int, db: DatabaseSession):
    success = await crud.delete_order_item(db, order_item_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Order Item not found')
    return
