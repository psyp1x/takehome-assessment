from typing import List, Dict, Any, Optional
from app.db.database import get_db_connection
from app.schemas.category import Category, CategoryWithAvgPrice

class CategoryService:
    @staticmethod
    def get_category_avg_price(category_id: int) -> Optional[CategoryWithAvgPrice]:
        """Get average price for a category and its subcategories."""
        conn = get_db_connection()
        cur = conn.cursor()

        # Get category name
        cur.execute("SELECT name FROM categories WHERE id = %s;", (category_id,))
        category_row = cur.fetchone()
        if not category_row:
            cur.close()
            conn.close()
            return None
        category_name = category_row['name']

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
        avg_price = float(avg_row['avg']) if avg_row['avg'] else 0.0

        cur.close()
        conn.close()
        return CategoryWithAvgPrice(
            category_name=category_name,
            average_price=round(avg_price, 2)
        )