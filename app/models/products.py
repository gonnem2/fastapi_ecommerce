from typing import List
from decimal import Decimal

from sqlalchemy import String, Boolean, Float, Integer, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.user import User
from app.schemas import Category


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    image_url: Mapped[str | None] = mapped_column(String(200), nullable=True)
    stock: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    rating: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, default=0.0)

    category: Mapped["Category"] = relationship(
        back_populates="products", uselist=False
    )
    user: Mapped["User"] = relationship(
        "User", back_populates="products", uselist=False
    )
    reviews: Mapped[List["Review"]] = relationship(back_populates="product")
