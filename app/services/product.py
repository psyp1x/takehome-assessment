from typing import List, Dict, Any, Optional
from app.db.database import get_db_connection
from app.schemas.product import Product, ProductCreate

class ProductService:
    @staticmethod
    def get_all_products() -> List[Dict[str, Any]]:
        """Get all products with name and price."""
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT name, price FROM products;")
        products = [{"product": row['name'], "price": float(row['price'])} for row in cur.fetchall()]
        cur.close()
        conn.close()
        return products

    @staticmethod
    def get_product_by_id(product_id: int) -> Optional[Dict[str, Any]]:
        """Get a single product by ID."""
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT name, price FROM products WHERE id = %s;", (product_id,))
        product_row = cur.fetchone()
        cur.close()
        conn.close()
        if product_row:
            return {"product": product_row['name'], "price": float(product_row['price'])}
        return None

    @staticmethod
    def create_product(product: ProductCreate) -> Dict[str, Any]:
        """Create a new product."""
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO products (name, price, category_id) VALUES (%s, %s, %s) RETURNING id;",
            (product.name, product.price, product.category_id)
        )
        new_id = cur.fetchone()['id']
        conn.commit()
        cur.close()
        conn.close()
        return {
            "id": new_id,
            "name": product.name,
            "price": product.price,
            "category_id": product.category_id
        }
