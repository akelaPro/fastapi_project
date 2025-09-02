from datetime import datetime
from typing import List, Optional
from sqlalchemy import DateTime, ForeignKey, String, func, Numeric, Text
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy.orm import Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(256), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(256), nullable=False)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), nullable=False)

    # Исправлено: правильный синтаксис relationship
    items: Mapped[List['Item']] = relationship(back_populates='owner', cascade='all, delete-orphan')
    
    # Исправлено: убрана лишняя запятая и кавычки
    refresh_tokens: Mapped[List['RefreshToken']] = relationship(
        back_populates='user', 
        cascade='all, delete-orphan'
    )

    orders: Mapped[List['Order']] = relationship(back_populates='user', cascade='all, delete-orphan')

    def __repr__(self) -> str:
        return f'<User(id={self.id}, email={self.email})>'

class Item(Base):
    __tablename__ = 'items'

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(256), index=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), nullable=False)
    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0.00)

    owner: Mapped['User'] = relationship(back_populates='items')
    order_items: Mapped[List['OrderItem']] = relationship(back_populates='item', cascade='all, delete-orphan')

    def __repr__(self) -> str:
        return f'<Item(id={self.id}, title={self.title})>'

class Order(Base):
    __tablename__ = 'orders'
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    total_amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(50), default='pending')
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), server_onupdate=func.now(), nullable=False)

    user: Mapped['User'] = relationship(back_populates='orders')
    order_items: Mapped[List['OrderItem']] = relationship(back_populates='order', cascade='all, delete-orphan')

    def __repr__(self) -> str:
        return f'<Order(id={self.id}, user_id={self.user_id}, status={self.status})>'

class OrderItem(Base):
    __tablename__ = 'order_items'
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    order_id: Mapped[int] = mapped_column(ForeignKey('orders.id', ondelete='CASCADE'), nullable=False)
    item_id: Mapped[int] = mapped_column(ForeignKey('items.id', ondelete='CASCADE'), nullable=False)
    quantity: Mapped[int] = mapped_column(default=1)
    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), nullable=False)

    order: Mapped['Order'] = relationship(back_populates='order_items')
    item: Mapped['Item'] = relationship(back_populates='order_items')

    def __repr__(self) -> str:
        return f'<OrderItem(id={self.id}, order_id={self.order_id}, item_id={self.item_id})>'

class RefreshToken(Base):
    __tablename__ = 'refresh_tokens'

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    token: Mapped[str] = mapped_column(String(512), unique=True, nullable=False)
    
    # Исправлено: правильный синтаксис mapped_column
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),nullable=False)

    # Исправлено: правильный синтаксис relationship
    user: Mapped['User'] = relationship(back_populates='refresh_tokens')

    def __repr__(self) -> str:
        return f'<RefreshToken(id={self.id}, user_id={self.user_id})>'