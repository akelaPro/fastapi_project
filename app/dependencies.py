from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.core.security import verify_token
from app.database import get_db
from app.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='auth/login') 

# Исправленная версия функции
async def get_current_user(
        token: Annotated[str, Depends(oauth2_scheme)],
        db: Annotated[AsyncSession, Depends(get_db)]
):
    print(f"Token received: {token}")
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail='Could not validate credentials',
        headers={'WWW-Authenticate': 'Bearer'},
    )
    try:
        payload = verify_token(token)
        if payload is None:
            print("Token verification failed: payload is None")
            raise credentials_exception
        
        user_id_str = payload.get('sub')
        if user_id_str is None:
            print("User ID not found in payload")
            raise credentials_exception
        
        print(f"Extracted user_id (string): {user_id_str}")
        
        # Преобразуем строку обратно в int для базы данных
        try:
            user_id = int(user_id_str)
        except (ValueError, TypeError):
            print(f"Invalid user ID format: {user_id_str}")
            raise credentials_exception
        
        print(f"Converted user_id (int): {user_id}")
        
        user = await crud.get_user(db, user_id)
        if not user:
            print(f"User not found with id: {user_id}")
            raise credentials_exception
        
        return user
    except JWTError as e:
        print(f"JWTError: {e}")
        raise credentials_exception


CurrentUser = Annotated[User, Depends(get_current_user)]