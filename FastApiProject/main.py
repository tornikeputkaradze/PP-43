# გაშვება: uvicorn main:app --reload
from fastapi import FastAPI

from core.config import settings
from routers import order_router, product_router, user_router

API_PREFIX = "/api/v1"

app = FastAPI(title=settings.app_name)

app.include_router(user_router.router, prefix=API_PREFIX)
app.include_router(product_router.router, prefix=API_PREFIX)
app.include_router(order_router.router, prefix=API_PREFIX)


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok"}
