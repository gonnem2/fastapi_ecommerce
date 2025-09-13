from typing import Annotated, List

from fastapi import APIRouter, Body, Depends, status, HTTPException
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db_depends import get_db
from app.schemas import CategoryCreate, Category
from app.models import Category as Category_table, Product as Product_table

router = APIRouter(
    prefix="/categories",
    tags=["categories"],
)


@router.get("/", response_model=List[Category])
async def get_all_categories(db: AsyncSession = Depends(get_db)):
    """
    Возвращает список всех категорий товаров.
    """
    stmt = select(Category_table).where(Category_table.is_active == True)
    categories = await db.scalars(stmt)

    return categories.all()


@router.post("/", response_model=Category, status_code=status.HTTP_201_CREATED)
async def create_category(
    new_category: Annotated[CategoryCreate, Body(...)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """
    Создаёт новую категорию.
    """

    if new_category.parent_id:
        stmt = select(Category_table).where(Category_table.id == new_category.parent_id)
        parent = await db.scalars(stmt)
        if parent.first() is None:
            raise HTTPException(status_code=400, detail="Parent category not found")

    db_category = Category_table(**new_category.model_dump())
    db.add(db_category)
    await db.commit()
    await db.refresh(db_category)
    return db_category


@router.put("/{category_id}")
async def update_category(
    category_id: int,
    new_category: Annotated[CategoryCreate, Body(...)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """
    Обновляет категорию по её ID.
    """

    stmt = select(Category_table).where(Category_table.id == category_id)
    db_category = await db.scalars(stmt)
    db_category = db_category.first()
    if db_category is None:
        raise HTTPException(status_code=404, detail="Category not found")

    if new_category.parent_id is not None:
        parent_stmt = select(Category_table).where(
            Category_table.id == new_category.parent_id
        )
        parent = await db.scalars(parent_stmt)
        if parent.first() is None:
            raise HTTPException(status_code=400, detail="Parent category not found")

    # Обновление категории
    await db.execute(
        update(Category_table)
        .where(Category_table.id == category_id)
        .values(**new_category.model_dump(exclude_unset=True))
    )
    await db.commit()
    await db.refresh(db_category)
    return db_category


@router.delete(
    "/{category_id}", status_code=status.HTTP_200_OK, response_model=Category
)
async def delete_category(
    category_id: int, db: Annotated[AsyncSession, Depends(get_db)]
):
    """
    Удаляет категорию по её ID.
    """
    stmt = select(Category_table).where(
        Category_table.id == category_id, Category_table.is_active == True
    )
    result = await db.scalars(stmt)
    category = result.first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    await db.execute(
        update(Category_table)
        .where(Category_table.id == category_id)
        .values(is_active=False)
    )
    await db.commit()
    await db.refresh(category)
    return category
