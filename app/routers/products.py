from typing import Annotated, List

from fastapi import APIRouter, status, Depends, HTTPException, Body
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.db_depends import get_db
from app.models import Category, Product
from app.schemas import ProductCreate, Product as ProductSchema

# Создаём маршрутизатор для товаров
router = APIRouter(
    prefix="/products",
    tags=["products"],
)


@router.get("/", response_model=List[ProductSchema], status_code=status.HTTP_200_OK)
async def get_all_products(db: Annotated[Session, Depends(get_db)]) -> List[ProductSchema]:
    """
    Возвращает список всех товаров.
    """
    stmt = select(Product).where(Product.is_active == True)
    result = db.scalars(stmt).all()

    return list(result)


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=ProductSchema)
async def create_product(product: Annotated[ProductCreate, Body(...)], db: Annotated[Session, Depends(get_db)]) -> ProductSchema:
    """
    Создаёт новый товар.
    """
    stmt_category_check = select(Category).where(Category.id == product.category_id)
    if not db.scalar(stmt_category_check):
        raise HTTPException(status_code=400, detail="Category not found")

    new_product = Product(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product


@router.get("/category/{category_id}", status_code=status.HTTP_200_OK, response_model=List[ProductSchema])
async def get_products_by_category(category_id: int, db: Annotated[Session, Depends(get_db)]) -> ProductSchema:
    """
    Возвращает список товаров в указанной категории по её ID.
    """

    stmt_category_check = select(Category).where(Category.id == category_id)
    if not db.scalar(stmt_category_check):
        raise HTTPException(status_code=403, detail="Category not found")

    stmt = select(Product).where(Product.category_id == category_id, Product.is_active == True)
    result = db.scalars(stmt).all()
    return list(result)



@router.get("/{product_id}", response_model=ProductSchema, status_code=status.HTTP_200_OK)
async def get_product(product_id: int, db: Annotated[Session, Depends(get_db)]) -> ProductSchema:
    """
    Возвращает детальную информацию о товаре по его ID.
    """
    stmt = select(Product).where(Product.id == product_id)
    result = db.scalars(stmt).first()
    if not result.is_active:
        raise HTTPException(status_code=404, detail="Product not found")
    return result


@router.put("/{product_id}")
async def update_product(product_id: int, db: Annotated[Session, Depends(get_db)], product: Annotated[ProductCreate, Body(...)]) -> ProductSchema:
    """
    Обновляет товар по его ID.
    """
    stmt_product_check = select(Product).where(Product.id == product_id)
    if not db.scalar(stmt_product_check):
        raise HTTPException(status_code=404, detail="Product not found")

    stmt_category_check = select(Category).where(Category.id == product.category_id)
    if not db.scalar(stmt_category_check):
        raise HTTPException(status_code=404, detail="Category not found")

    stmt = select(Product).where(Product.id == product_id)
    db_product = db.scalar(stmt)
    for key, value in product.model_dump().items():
        setattr(db_product, key, value)
    db.commit()
    db.refresh(db_product)
    return db_product


@router.delete("/{product_id}")
async def delete_product(product_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Удаляет товар по его ID.
    """
    stmt_product_check = select(Product).where(Product.id == product_id)
    if not (product := db.scalar(stmt_product_check)):
        raise HTTPException(status_code=404, detail="Product not found")
    product.is_active = False
    db.commit()
    db.refresh(product)
    return product

