from typing import List, Annotated

from fastapi import APIRouter, HTTPException
from fastapi.params import Depends
from database import get_db

router = APIRouter()


@router.get("/", response_model=List[UserSchema])
async def get_users(db: Annotated[Session, Depends(get_db)]):
    stmt = select(UserModel).where(UserModel.is_active == True)
    users = db.scalars(stmt).all()
    if not users:
        raise HTTPException(status_code=404, detail="User not found")
    return users
