from fastapi import FastAPI

from app.routers.products import router as products_router
from app.routers.categories import router as categories_router


app = FastAPI()

app.include_router(products_router)
app.include_router(categories_router)


# Корневой эндпоинт для проверки
@app.get("/")
async def root():
    """
    Корневой маршрут, подтверждающий, что API работает.
    """
    return {"message": "Добро пожаловать в API интернет-магазина!"}
