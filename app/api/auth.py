from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app import crud, schemas


from app.core.security import create_access_token, create_refresh_token
from app.database import DatabaseSession
from app.dependencies import CurrentUser


router = APIRouter(prefix='/auth', tags=['auth'])

@router.post(
    '/login', response_model=schemas.Token,
    summary='Login iser',
    description='auhenticate user and return jwt token'
)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: DatabaseSession
):
    user = await crud.authenticate_user(
        db, form_data.username, form_data.password
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='incorrected email or password',
            headers={'WWW-Authenticate': 'Bearer'},
        )
    
    access_token = create_access_token(data={'sub': user.id})
    refresh_token = create_refresh_token(data={'sub': user.id})

    await crud.create_refresh_token_db(db, user.id, refresh_token)

    return {
    'access_token': access_token,  # ✅ Правильно
    'refresh_token': refresh_token,
    'token_type': 'bearer'
}

router.post(
    '/refresh',
    response_model=schemas.Token,
    summary='Refresh token',
    description='refresh accsess toen'
)
async def refresh_token(
        refresh_data: schemas.RefreshTokenRequest,
        db: DatabaseSession
):
    from app.core.security import verify_token

    payload = verify_token(refresh_data.refresh_token)
    if not payload or payload.get('type') != 'refresh':
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail='invalid refresh token')
    
    refresh_token_db = await crud.create_refresh_token_db(db, refresh_data.refresh_token)
    if not refresh_token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail='invalid revoked token')
    
    user_id = payload.get('sub')
    if not refresh_token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail='invalid  token payload')
    
    access_token = create_access_token(data={'sub': user_id})
    new_refresh_token = create_refresh_token(data={'sub': user_id})

    await crud.revoke_refresh_token(db, refresh_data.refresh_token)
    await crud.create_refresh_token_db(db, user_id, new_refresh_token)


    return {
    'access_token': access_token,  # ✅ Правильно
    'refresh_token': new_refresh_token,
    'token_type': 'bearer'
}



@router.post(
    '/logout', 
    status_code=status.HTTP_204_NO_CONTENT,
    summary='logout user',
    description=' revoke refresh token'
)
async def logout(
    refresh_data: schemas.RefreshTokenRequest,
    db: DatabaseSession
):
    succsess = await crud.revoke_refresh_token(db, refresh_data.refresh_token)

    if not succsess:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail='refresh token nor found')
    

@router.get(
    '/me',
    response_model=schemas.UserResponse,
    summary='get current user',
    description='get information about current user'
)
async def get_me(current_user: CurrentUser):
    return current_user