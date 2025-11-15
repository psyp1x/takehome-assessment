from pydantic import BaseModel
from typing import Optional

class CategoryBase(BaseModel):
    name: str
    parent_id: Optional[int] = None

class CategoryCreate(CategoryBase):
    pass

class Category(CategoryBase):
    id: int

    class Config:
        from_attributes = True

class CategoryWithAvgPrice(BaseModel):
    category_name: str
    average_price: float