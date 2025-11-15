from typing import List, Dict, Any, Optional
from app.db.database import get_db_connection
from app.schemas.category import Category, CategoryWithAvgPrice, CategoryCreate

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

    @staticmethod
    def get_all_categories() -> List[Dict[str, Any]]:
        """Get all categories."""
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, name, parent_id FROM categories ORDER BY id;")
        categories = [{"id": row['id'], "name": row['name'], "parent_id": row['parent_id']} for row in cur.fetchall()]
        cur.close()
        conn.close()
        return categories

    @staticmethod
    def get_category_by_id(category_id: int) -> Optional[Dict[str, Any]]:
        """Get a single category by ID."""
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, name, parent_id FROM categories WHERE id = %s;", (category_id,))
        category_row = cur.fetchone()
        cur.close()
        conn.close()
        if category_row:
            return {"id": category_row['id'], "name": category_row['name'], "parent_id": category_row['parent_id']}
        return None

    @staticmethod
    def create_category(category: CategoryCreate) -> Dict[str, Any]:
        """Create a new category."""
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO categories (name, parent_id) VALUES (%s, %s) RETURNING id;",
            (category.name, category.parent_id)
        )
        new_id = cur.fetchone()['id']
        conn.commit()
        cur.close()
        conn.close()
        return {
            "id": new_id,
            "name": category.name,
            "parent_id": category.parent_id
        }

    @staticmethod
    def update_category(category_id: int, category: CategoryCreate) -> Optional[Dict[str, Any]]:
        """Update an existing category."""
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE categories SET name = %s, parent_id = %s WHERE id = %s RETURNING id;",
            (category.name, category.parent_id, category_id)
        )
        updated_row = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        if updated_row:
            return {
                "id": category_id,
                "name": category.name,
                "parent_id": category.parent_id
            }
        return None

    @staticmethod
    def delete_category(category_id: int) -> tuple[bool, str]:
        """Delete a category by ID.

        Returns:
            tuple: (success: bool, reason: str)
            - (True, "") if deleted successfully
            - (False, "not_found") if category doesn't exist
            - (False, "has_dependencies") if category has products or subcategories
        """
        conn = get_db_connection()
        cur = conn.cursor()

        # Check if category exists
        cur.execute("SELECT COUNT(*) FROM categories WHERE id = %s;", (category_id,))
        if cur.fetchone()['count'] == 0:
            cur.close()
            conn.close()
            return False, "not_found"

        # Check if category has products
        cur.execute("SELECT COUNT(*) FROM products WHERE category_id = %s;", (category_id,))
        product_count = cur.fetchone()['count']

        # Check if category has subcategories
        cur.execute("SELECT COUNT(*) FROM categories WHERE parent_id = %s;", (category_id,))
        subcategory_count = cur.fetchone()['count']

        if product_count > 0 or subcategory_count > 0:
            cur.close()
            conn.close()
            return False, "has_dependencies"

        cur.execute("DELETE FROM categories WHERE id = %s;", (category_id,))
        deleted = cur.rowcount > 0
        conn.commit()
        cur.close()
        conn.close()
        return deleted, ""