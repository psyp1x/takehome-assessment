from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from app.services.product import ProductService
from app.schemas.product import ProductCreate

router = APIRouter()

@router.get("/products", response_model=List[Dict[str, Any]])
async def get_products():
    """Get all products with name and price."""
    return ProductService.get_all_products()

@router.get("/products/{product_id}")
async def get_product(product_id: int):
    """Get a single product by ID."""
    product = ProductService.get_product_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.post("/products")
async def create_product(product: ProductCreate):
    """Create a new product."""
    try:
        return ProductService.create_product(product)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/products/{product_id}")
async def update_product(product_id: int, product: ProductCreate):
    """Update an existing product."""
    try:
        updated_product = ProductService.update_product(product_id, product)
        if not updated_product:
            raise HTTPException(status_code=404, detail="Product not found")
        return updated_product
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/products/{product_id}")
async def delete_product(product_id: int):
    """Delete a product by ID."""
    deleted = ProductService.delete_product(product_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted successfully"}
