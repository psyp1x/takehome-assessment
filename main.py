from fastapi import FastAPI, HTTPException
import psycopg2
import os
from typing import List, Dict, Any

app = FastAPI()

# Database connection
def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get('DB_HOST', 'db'),
        database=os.environ.get('POSTGRES_DB', 'demo'),
        user=os.environ.get('POSTGRES_USER', 'demouser'),
        password=os.environ.get('POSTGRES_PASSWORD', 'password123')
    )

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/products")
async def get_products():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT name, price FROM products;")
    products = [{"product": row[0], "price": float(row[1])} for row in cur.fetchall()]
    cur.close()
    conn.close()
    return products

@app.get("/category/{category_id}/avg-price")
async def get_category_avg_price(category_id: int):
    conn = get_db_connection()
    cur = conn.cursor()

    # Get category name
    cur.execute("SELECT name FROM categories WHERE id = %s;", (category_id,))
    category_row = cur.fetchone()
    if not category_row:
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Category not found")
    category_name = category_row[0]

    # Get average price using recursive CTE for subcategories
    cur.execute("""
        WITH RECURSIVE subcategories AS (
            SELECT id FROM categories WHERE id = %s
            UNION ALL
            SELECT c.id FROM categories c
            INNER JOIN subcategories s ON c.parent_id = s.id
        )
        SELECT AVG(p.price) FROM products p
        WHERE p.category_id IN (SELECT id FROM subcategories);
    """, (category_id,))
    avg_row = cur.fetchone()
    avg_price = float(avg_row[0]) if avg_row[0] else 0.0

    cur.close()
    conn.close()
    return {"category_name": category_name, "average_price": round(avg_price, 2)}

@app.get("/products/{product_id}")
async def get_product(product_id: int):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT name, price FROM products WHERE id = %s;", (product_id,))
    product_row = cur.fetchone()
    cur.close()
    conn.close()
    if not product_row:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"product": product_row[0], "price": float(product_row[1])}

@app.post("/products")
async def create_product(product: Dict[str, Any]):
    name = product.get("name")
    price = product.get("price")
    category_id = product.get("category_id")
    if not all([name, price, category_id]):
        raise HTTPException(status_code=400, detail="Missing required fields")
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO products (name, price, category_id) VALUES (%s, %s, %s) RETURNING id;", (name, price, category_id))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"id": new_id, "name": name, "price": price, "category_id": category_id}
