from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional, List, Annotated
from datetime import datetime
from decimal import Decimal
from pydantic import Field

# User Schemas
class UserBase(BaseModel):
    email: Annotated[EmailStr, Field(..., example="user@example.com")]
    full_name: Annotated[str, Field(..., min_length=2, max_length=100, example="John Doe")]

class UserCreate(UserBase):
    password: Annotated[str, Field(..., min_length=8, example="securepassword123")]





class UserUpdate(BaseModel):
    email: Annotated[Optional[EmailStr], Field(None, example="newemail@example.com")]
    full_name: Annotated[Optional[str], Field(None, min_length=2, max_length=100, example="Jane Smith")]
    password: Annotated[Optional[str], Field(None, min_length=8, example="newpassword123")]

class User(UserBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# Item Schemas
# Item Schemas
class ItemBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, example="My Item")
    description: Optional[str] = Field(None, example="Item description")
    price: Decimal = Field(..., ge=0, example=19.99)  # ИЗМЕНЕНО: gt=0 → ge=0

class ItemCreate(ItemBase):
    pass

class ItemUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=100, example="Updated Item")
    description: Optional[str] = Field(None, example="Updated description")
    price: Optional[Decimal] = Field(None, ge=0, example=25.50)  # ИЗМЕНЕНО: gt=0 → ge=0

class Item(ItemBase):
    id: int
    owner_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# Response Schemas with relationships
class ItemWithOwner(Item):
    owner: User
# OrderItem Schemas
class OrderItemBase(BaseModel):
    item_id: Annotated[int, Field(..., example=1)]
    quantity: Annotated[int, Field(1, ge=1, example=2)]  # Количество по умолчанию 1, минимум 1

class OrderItemCreate(OrderItemBase):
    pass

class OrderItemUpdate(BaseModel):
    quantity: Annotated[Optional[int], Field(None, ge=1, example=3)]

class OrderItem(OrderItemBase):
    id: int
    order_id: int
    price: Decimal  # Без ограничения gt=0
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# Order Schemas
class OrderBase(BaseModel):
    user_id: Annotated[int, Field(..., example=1)]
    status: Annotated[str, Field("pending", example="completed")]

class OrderCreate(OrderBase):
    order_items: List[OrderItemCreate] = [] # Список товаров в заказе при создании

class OrderUpdate(BaseModel):
    status: Annotated[Optional[str], Field(None, example="shipped")]

class Order(OrderBase):
    id: int
    total_amount: Decimal
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

# Response Schemas with relationships
class OrderWithItems(Order):
    order_items: List[OrderItem] = []

class OrderItemWithOrder(OrderItem):
    order: Order
    item: Item # Include Item details with each OrderItem

# Response Schemas with relationships
class UserWithItems(User):
    items: List[Item] = []

class ItemWithOwner(Item):
    owner: User

# Health Check
class HealthCheckResponse(BaseModel):
    status: str
    timestamp: datetime
    database: str

# Error Responses
class ErrorResponse(BaseModel):
    detail: str
    error_code: Optional[str] = None

# Stats
class DatabaseStatsResponse(BaseModel):
    stats: dict
    status: str
    timestamp: str


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = 'bearer'

class TokenData(BaseModel):
    user_id: int | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class RedreshToken(BaseModel):
    refresh_token: str

class RefreshTokenRequest(BaseModel):
    refresh_token: str


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
