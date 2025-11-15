from fastapi import APIRouter, HTTPException
from app.services.category import CategoryService

router = APIRouter()

@router.get("/category/{category_id}/avg-price")
async def get_category_avg_price(category_id: int):
    """Get average price for a category and its subcategories."""
    result = CategoryService.get_category_avg_price(category_id)
    if not result:
        raise HTTPException(status_code=404, detail="Category not found")
    return result
