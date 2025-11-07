from typing import Annotated, List

from fastapi import APIRouter, status, Depends, HTTPException, Body
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_seller
from app.db_depends import get_db
from app.models import Category, Product
from app.schemas import ProductCreate, Product as ProductSchema
from app.models.user import User as UserModel

# Создаём маршрутизатор для товаров
router = APIRouter(
    prefix="/products",
    tags=["products"],
)


@router.get("/", response_model=List[ProductSchema], status_code=status.HTTP_200_OK)
async def get_all_products(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> List[ProductSchema]:
    """
    Возвращает список всех товаров.
    """

    stmt = (
        select(Product)
        .join(Category)
        .where(
            Product.is_active == True,
            Product.stock > 0,
            Category.is_active == True,
        )
    )
    result = await db.scalars(stmt)

    return list(result.all())


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=ProductSchema)
async def create_product(
    product: Annotated[ProductCreate, Body(...)],
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: UserModel = Depends(get_current_seller),
) -> ProductSchema:
    """
    Создаёт новый товар.
    """
    stmt_category_check = select(Category).where(
        Category.id == product.category_id, Category.is_active == True
    )
    if not await db.scalar(stmt_category_check):
        raise HTTPException(status_code=400, detail="Category not found")

    new_product = Product(**product.model_dump(), user_id=current_user.id)
    db.add(new_product)
    await db.commit()
    await db.refresh(new_product)
    return new_product


@router.get(
    "/category/{category_id}",
    status_code=status.HTTP_200_OK,
    response_model=List[ProductSchema],
)
async def get_products_by_category(
    category_id: int, db: Annotated[AsyncSession, Depends(get_db)]
) -> List[ProductSchema]:
    """
    Возвращает список товаров в указанной категории по её ID.
    """

    stmt_category_check = select(Category).where(
        Category.id == category_id,
        Category.is_active == True,
    )
    if not await db.scalar(stmt_category_check):
        raise HTTPException(status_code=403, detail="Category not found")

    stmt = select(Product).where(
        Product.category_id == category_id, Product.is_active == True
    )
    result = await db.scalars(stmt)
    return list(result.all())


@router.get(
    "/{product_id}", response_model=ProductSchema, status_code=status.HTTP_200_OK
)
async def get_product(
    product_id: int, db: Annotated[AsyncSession, Depends(get_db)]
) -> ProductSchema:
    """
    Возвращает детальную информацию о товаре по его ID.
    """
    stmt = (
        select(Product)
        .join(Category)
        .where(
            Product.id == product_id,
            Product.is_active == True,
            Category.is_active == True,
        )
    )
    result = await db.scalars(stmt)
    result = result.first()
    if not result:
        raise HTTPException(status_code=404, detail="Product not found")
    return result


@router.put("/{product_id}")
async def update_product(
    product_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    product: Annotated[ProductCreate, Body(...)],
    current_user: UserModel = Depends(get_current_seller),
) -> ProductSchema:
    """
    Обновляет товар по его ID.
    """
    stmt_product_check = select(Product).where(
        Product.id == product_id, Product.is_active == True
    )
    result = await db.scalars(stmt_product_check)
    db_product = result.first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")

    stmt_category_check = select(Category).where(
        Category.id == product.category_id, Category.is_active == True
    )
    if not db.scalar(stmt_category_check):
        raise HTTPException(status_code=404, detail="Category not found")

    await db.execute(
        update(Product).where(Product.id == product_id).values(**product.model_dump())
    )
    await db.commit()
    await db.refresh(db_product)
    return db_product


@router.delete("/{product_id}")
async def delete_product(
    product_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: UserModel = Depends(get_current_seller),
):
    """
    Удаляет товар по его ID.
    """
    stmt_product_check = select(Product).where(
        Product.id == product_id, Product.is_active == True
    )

    result = await db.scalars(stmt_product_check)
    product = result.first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    await db.execute(
        update(Product).where(Product.id == product_id).values(is_active=False)
    )
    await db.commit()
    await db.refresh(product)
    return product
