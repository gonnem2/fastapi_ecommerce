from collections.abc import Sequence
from decimal import Decimal
from functools import reduce
from typing import List, Annotated

from fastapi import APIRouter, Depends, Path, HTTPException, Body, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_buyer, get_current_admin
from app.db_depends import get_db
from app.models import Review as ReviewModel, Product as ProductModel, User as UserModel
from app.schemas import Review as ReviewSchema, ReviewCreate

router = APIRouter(tags=["reviews"])


@router.get(
    "/reviews/",
    status_code=status.HTTP_200_OK,
    summary="Возвращает все активные отзывы",
    response_model=List[ReviewSchema],
)
async def get_reviews(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> List[ReviewSchema]:
    """Возвращает список всех активных отзывов."""
    stmt = select(ReviewModel).where(ReviewModel.is_active.is_(True))
    result = await db.scalars(stmt)
    return list(result.all())


@router.get(
    "/products/{product_id}/reviews/",
    status_code=status.HTTP_200_OK,
    summary="Возвращает отзывы по ID продукта",
    response_model=List[ReviewSchema],
)
async def get_reviews_by_product_id(
    product_id: Annotated[int, Path(gt=0, description="ID продукта")],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> List[ReviewSchema]:
    """Возвращает отзывы по конкретному товару."""
    # Проверяем существование продукта
    stmt_check_product = select(ProductModel).where(
        ProductModel.id == product_id, ProductModel.is_active.is_(True)
    )
    if not await db.scalar(stmt_check_product):
        raise HTTPException(status_code=404, detail="Product not found")

    # Получаем отзывы
    stmt = select(ReviewModel).where(
        ReviewModel.is_active.is_(True),
        ReviewModel.product_id == product_id,
    )
    result = await db.scalars(stmt)
    return list(result.all())


async def rescore_rating(
    product_id: int,
    new_grade: Decimal,
    db: AsyncSession,
) -> None:
    """Пересчитывает средний рейтинг продукта после нового отзыва."""
    try:
        stmt = select(ReviewModel).where(
            ReviewModel.is_active.is_(True),
            ReviewModel.product_id == product_id,
        )
        result = await db.scalars(stmt)
        reviews: Sequence[ReviewModel] = result.all()

        # Новое среднее значение
        if not reviews:
            new_rating = new_grade
        else:
            sum_of_ratings = sum(r.grade for r in reviews)
            new_rating = round((sum_of_ratings + new_grade) / (len(reviews) + 1), 2)

        stmt_update = (
            update(ProductModel)
            .where(ProductModel.id == product_id)
            .values(rating=new_rating)
        )
        await db.execute(stmt_update)
    except Exception as ex:
        raise HTTPException(status_code=500, detail=f"Rating update failed: {ex}")


@router.post(
    "/reviews/",
    status_code=status.HTTP_201_CREATED,
    summary="Создает новый отзыв от покупателя",
    response_model=ReviewSchema,
)
async def create_review(
    current_user: Annotated[UserModel, Depends(get_current_buyer)],
    new_review_from_user: Annotated[ReviewCreate, Body(...)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ReviewSchema:
    """Создает новый отзыв, пересчитывает рейтинг продукта."""
    stmt = select(ProductModel).where(
        ProductModel.id == new_review_from_user.product_id
    )
    if not await db.scalar(stmt):
        raise HTTPException(status_code=404, detail="Product not found")

    new_review = ReviewModel(
        user_id=current_user.id,
        product_id=new_review_from_user.product_id,
        comment=new_review_from_user.comment,
        grade=new_review_from_user.grade,
    )
    db.add(new_review)

    await rescore_rating(
        product_id=new_review_from_user.product_id,
        new_grade=new_review_from_user.grade,
        db=db,
    )

    await db.commit()
    await db.refresh(new_review)
    return new_review


@router.delete(
    "/reviews/{review_id}",
    status_code=status.HTTP_200_OK,
    summary="Мягкое удаление отзыва",
)
async def delete_review(
    review_id: Annotated[int, Path(gt=0)],
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserModel, Depends(get_current_admin)],
) -> dict[str, str]:
    """Деактивирует (soft-delete) отзыв по ID."""
    stmt = select(ReviewModel).where(
        ReviewModel.id == review_id, ReviewModel.is_active.is_(True)
    )
    if not await db.scalar(stmt):
        raise HTTPException(status_code=404, detail="Review not found")

    stmt_delete = (
        update(ReviewModel).where(ReviewModel.id == review_id).values(is_active=False)
    )
    await db.execute(stmt_delete)
    await db.commit()
    return {"message": "Review deleted successfully"}
