from fastapi import APIRouter
from app.routes.routers import products, categories

api_router = APIRouter()

# Include all route modules
api_router.include_router(products.router, tags=["products"])
api_router.include_router(categories.router, tags=["categories"])
