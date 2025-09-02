from typing import Annotated, List
from fastapi import APIRouter, HTTPException, Depends, status, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import DatabaseSession
from app import crud, schemas
from app.models import User
from app.tasks.email_tasks import send_welcome_email

router = APIRouter(prefix="/users", tags=["users"])

@router.post(
    "/",
    response_model=schemas.User,
    status_code=status.HTTP_201_CREATED,
    summary="Create new user",
    description="Create a new user with email, full name and password"
)
async def create_user(
    user: schemas.UserCreate,
    db: DatabaseSession
):
    """
    Create a new user.
    
    - **email**: must be unique and valid email
    - **full_name**: 2-100 characters
    - **password**: at least 8 characters
    """
    try:
        new_user =  await crud.create_user(db, user)

        send_welcome_email.delay(
            email_to=new_user.email,
            user_name=new_user.full_name
        )
        return new_user
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get(
    "/",
    response_model=List[schemas.User],
    summary="Get all users",
    description="Get list of users with pagination"
)
async def read_users(
    db: DatabaseSession,
    skip: Annotated[int, Query(ge=0, description="Number of users to skip")] = 0,
    limit: Annotated[int, Query(ge=1, le=100, description="Number of users to return")] = 100,
    
):
    """
    Get list of users.
    
    - **skip**: number of users to skip (for pagination)
    - **limit**: number of users to return (max 100)
    """
    return await crud.get_users(db, skip=skip, limit=limit)

@router.get('/{user_id}', response_model=schemas.UserWithItems,
            summary='Get user by id',
            description='Get user details'
)
async def read_user(user_id: Annotated[int, Path(ge=1, description='User id')], db: DatabaseSession):
    user = await crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='net takogo chela')
    return user

@router.put('/{user_id}', response_model=schemas.User,
        summary='Update User',
        description='Update user informations'        
)
async def update_user(user_id: Annotated[int, Path(ge=1, description='User id')], user_data: schemas.UserUpdate, db: DatabaseSession):
    user = await crud.update_user(db, user_id, user_data)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='net takogo chela')
    return user

@router.delete('/{user_id}', status_code=status.HTTP_204_NO_CONTENT,
        summary='Delete User',
        description='Delete user information'        
)
async def delete_user(user_id: Annotated[int, Path(ge=1, description='User id')], db: DatabaseSession):
    success = await crud.delete_user(db, user_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='net takogo chela')

@router.get(
    "/{user_id}/items",
    response_model=List[schemas.Item],
    summary="Get user items",
    description="Get all items belonging to a user"
)
async def read_user_items(
    db: DatabaseSession,
    user_id: Annotated[int, Path(ge=1, description="User ID")],
    skip: Annotated[int, Query(ge=0, description="Number of items to skip")] = 0,
    limit: Annotated[int, Query(ge=1, le=100, description="Number of items to return")] = 100,
):
    """
    Get user's items.
    
    - **user_id**: ID of the user
    - **skip**: number of items to skip
    - **limit**: number of items to return
    """
    # Проверяем что пользователь существует
    user = await crud.get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )
    
    # Получаем items пользователя
    items = await crud.get_user_items(db, user_id)
    return items[skip:skip + limit]