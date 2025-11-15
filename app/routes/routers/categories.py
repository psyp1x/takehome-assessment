from fastapi import APIRouter, HTTPException
from typing import List
from app.services.category import CategoryService
from app.schemas.category import Category, CategoryCreate

router = APIRouter()

@router.get("/categories", response_model=List[Category])
async def get_categories():
    """Get all categories."""
    return CategoryService.get_all_categories()

@router.get("/categories/{category_id}", response_model=Category)
async def get_category(category_id: int):
    """Get a single category by ID."""
    category = CategoryService.get_category_by_id(category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category

@router.post("/categories", response_model=Category)
async def create_category(category: CategoryCreate):
    """Create a new category."""
    return CategoryService.create_category(category)

@router.put("/categories/{category_id}", response_model=Category)
async def update_category(category_id: int, category: CategoryCreate):
    """Update an existing category."""
    updated_category = CategoryService.update_category(category_id, category)
    if not updated_category:
        raise HTTPException(status_code=404, detail="Category not found")
    return updated_category

@router.delete("/categories/{category_id}")
async def delete_category(category_id: int):
    """Delete a category by ID."""
    success, reason = CategoryService.delete_category(category_id)
    if not success:
        if reason == "not_found":
            raise HTTPException(status_code=404, detail="Category not found")
        elif reason == "has_dependencies":
            raise HTTPException(status_code=400, detail="Cannot delete category with existing products or subcategories")
    return {"message": "Category deleted successfully"}

@router.get("/category/{category_id}/avg-price")
async def get_category_avg_price(category_id: int):
    """Get average price for a category and its subcategories."""
    result = CategoryService.get_category_avg_price(category_id)
    if not result:
        raise HTTPException(status_code=404, detail="Category not found")
    return result
