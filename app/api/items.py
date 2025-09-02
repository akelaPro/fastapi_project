from typing import Annotated, List
from fastapi import APIRouter, HTTPException, Depends, status, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import DatabaseSession
from app import crud, schemas

router = APIRouter(prefix="/items", tags=["items"])


@router.get('/', response_model=List[schemas.ItemWithOwner], summary='Get all items')
async def read_items(skip: Annotated[int, Query(ge=0, description='number of items to skip')],
                    limit: Annotated[int, Query(le=100, description='number of items to return')],
                    db: DatabaseSession):
    return await crud.get_items(db, skip, limit)


@router.get('/{item_id}', response_model=schemas.ItemWithOwner, summary='Get item by id')
async def read_item(item_id: Annotated[int, Path(ge=1, description='item id')], db: DatabaseSession):
    item = await crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Item not found')
    return item


@router.post(
    "/",
    response_model=schemas.Item,
    status_code=status.HTTP_201_CREATED,
    summary="Create new item",
    description="Create a new item"
)
async def create_item_for_user(
    user_id: Annotated[int, Query(ge=1, description='User id')],
    item: schemas.ItemCreate,
    db: DatabaseSession
):
    user = await crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='User not found')
    return await crud.create_item(db, item, user_id)


@router.put('/{item_id}', response_model=schemas.Item,
           summary='Update item',
           description='Update item information')
async def update_item(item_id: Annotated[int, Path(ge=1, description='item id')],
                     item_data: schemas.ItemUpdate,
                     db: DatabaseSession):
    item = await crud.update_item(db, item_id, item_data)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Item not found')
    return item


@router.delete('/{item_id}', status_code=status.HTTP_204_NO_CONTENT,
              summary='Delete item',
              description='Delete item information')
async def delete_item(item_id: Annotated[int, Path(ge=1, description='item id')],
                     db: DatabaseSession):
    success = await crud.delete_item(db, item_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Item not found')