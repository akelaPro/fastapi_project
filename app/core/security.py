from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext
from .config import auth_setting
from jose import JWTError, jwt

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    print(f"📝 Creating token for data: {data}")
    
    # Преобразуем user_id в строку
    if 'sub' in to_encode:
        to_encode['sub'] = str(to_encode['sub'])
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=auth_setting.ACCSESS_TOKEN_EXPIRIE_MINUTES)

    to_encode.update({'exp': expire, 'type': 'access'})
    encode_jwt = jwt.encode(
        to_encode,
        auth_setting.SECRET_KEY,
        algorithm=auth_setting.ALGORITM  # Исправлено ALGORITM -> ALGORITHM
    )
    print(f"✅ Token created: {encode_jwt}")
    return encode_jwt

def create_refresh_token(data: dict) -> str:
    """Создает JWT refresh token"""
    to_encode = data.copy()
    
    # Преобразуем user_id в строку
    if 'sub' in to_encode:
        to_encode['sub'] = str(to_encode['sub'])
    
    expire = datetime.now(timezone.utc) + timedelta(days=auth_setting.REFRESH_TOKEN_EXPIRIE_DAY)
    
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(
        to_encode, 
        auth_setting.SECRET_KEY, 
        algorithm=auth_setting.ALGORITM  # Исправлено ALGORITM -> ALGORITHM
    )
    return encoded_jwt



def verify_token(token: str) -> dict:
    try:
        print(f"🔐 Verifying token: {token}")
        print(f"🔑 Using SECRET_KEY: {auth_setting.SECRET_KEY}")
        print(f"🔧 Using ALGORITHM: {auth_setting.ALGORITM}")
        
        payload = jwt.decode(
            token,
            auth_setting.SECRET_KEY,
            algorithms=[auth_setting.ALGORITM]
        )
        print(f"✅ Token decoded successfully: {payload}")
        return payload
    except JWTError as e:
        print(f"❌ JWT Error: {e}")
        return None
    except Exception as e:
        print(f"❌ Unexpected error in verify_token: {e}")
        return None