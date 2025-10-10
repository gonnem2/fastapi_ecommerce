from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException
from pydantic import BaseModel, Field, ConfigDict, EmailStr, field_validator
from typing import Optional

from app.models.user import UserRole


class CategoryCreate(BaseModel):
    """
    Модель для создания и обновления категории.
    Используется в POST и PUT запросах.
    """

    name: str = Field(
        min_length=3, max_length=50, description="Название категории (3-50 символов)"
    )
    parent_id: Optional[int] = Field(
        default=None, description="ID родительской категории, если есть"
    )


class Category(BaseModel):
    """
    Модель для ответа с данными категории.
    Используется в GET-запросах.
    """

    id: int = Field(description="Уникальный идентификатор категории")
    name: str = Field(description="Название категории")
    parent_id: Optional[int] = Field(
        None, description="ID родительской категории, если есть"
    )
    is_active: bool = Field(description="Активность категории")

    model_config = ConfigDict(from_attributes=True)


class ProductCreate(BaseModel):
    """
    Модель для создания и обновления товара.
    Используется в POST и PUT запросах.
    """

    name: str = Field(
        min_length=3, max_length=100, description="Название товара (3-100 символов)"
    )
    description: Optional[str] = Field(
        None, max_length=500, description="Описание товара (до 500 символов)"
    )
    price: float = Field(gt=0, description="Цена товара (больше 0)")
    image_url: Optional[str] = Field(
        None, max_length=200, description="URL изображения товара"
    )
    stock: int = Field(ge=0, description="Количество товара на складе (0 или больше)")
    category_id: int = Field(description="ID категории, к которой относится товар")


class Product(BaseModel):
    """
    Модель для ответа с данными товара.
    Используется в GET-запросах.
    """

    id: int = Field(description="Уникальный идентификатор товара")
    name: str = Field(description="Название товара")
    description: Optional[str] = Field(None, description="Описание товара")
    price: float = Field(description="Цена товара")
    image_url: Optional[str] = Field(None, description="URL изображения товара")
    stock: int = Field(description="Количество товара на складе")
    category_id: int = Field(description="ID категории")
    is_active: bool = Field(description="Активность товара")
    rating: Decimal

    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):

    email: EmailStr = Field(description="Email пользователя")
    password: str = Field(min_length=3, description="Пароль (минимум 8 символов)")
    role: UserRole = Field(
        default=UserRole.Buyer, description="Роль: 'buyer' или 'seller'"
    )


class User(BaseModel):
    id: int
    email: EmailStr
    is_active: bool
    role: str
    model_config = ConfigDict(from_attributes=True)


class Review(BaseModel):
    id: int
    user_id: int
    product_id: int
    comment: str
    comment_date: datetime
    grade: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class ReviewCreate(BaseModel):
    product_id: int
    comment: str
    grade: int = Field(ge=1, le=5, description="Grade from 1 to 5")
