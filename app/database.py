from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase

engine = create_async_engine(
    "postgresql+asyncpg://postgres:1111@localhost:5432/ecommerce_db",
    echo=True,
)

async_session_maker = async_sessionmaker(bind=engine, class_=AsyncSession)


class Base(DeclarativeBase): ...
