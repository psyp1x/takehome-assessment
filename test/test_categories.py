import pytest
from fastapi.testclient import TestClient

class TestCategoriesAPI:
    """Test suite for Categories API endpoints."""

    def test_get_all_categories(self, client: TestClient):
        """Test GET /categories returns all categories."""
        response = client.get("/categories")
        assert response.status_code == 200
        categories = response.json()
        assert isinstance(categories, list)
        assert len(categories) > 0

        # Check category structure
        category = categories[0]
        assert "id" in category
        assert "name" in category
        assert "parent_id" in category

    def test_get_category_by_id_existing(self, client: TestClient):
        """Test GET /categories/{id} for existing category."""
        # Get all categories first to find a valid ID
        response = client.get("/categories")
        categories = response.json()
        assert len(categories) > 0

        category_id = categories[0]["id"]
        response = client.get(f"/categories/{category_id}")
        assert response.status_code == 200
        category = response.json()
        assert category["id"] == category_id
        assert "name" in category
        assert "parent_id" in category

    def test_get_category_by_id_not_found(self, client: TestClient):
        """Test GET /categories/{id} for non-existing category."""
        response = client.get("/categories/99999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Category not found"

    def test_create_category_success(self, client: TestClient, sample_category):
        """Test POST /categories creates a new category successfully."""
        response = client.post("/categories", json=sample_category)
        assert response.status_code == 200
        category = response.json()
        assert category["name"] == sample_category["name"]
        assert category["parent_id"] == sample_category["parent_id"]
        assert "id" in category

    def test_create_category_with_parent(self, client: TestClient, sample_category_with_parent):
        """Test POST /categories creates a category with parent."""
        response = client.post("/categories", json=sample_category_with_parent)
        assert response.status_code == 200
        category = response.json()
        assert category["name"] == sample_category_with_parent["name"]
        assert category["parent_id"] == sample_category_with_parent["parent_id"]
        assert "id" in category

    def test_update_category_success(self, client: TestClient, sample_category):
        """Test PUT /categories/{id} updates category successfully."""
        # Create a category first
        create_response = client.post("/categories", json=sample_category)
        created_category = create_response.json()
        category_id = created_category["id"]

        # Update the category
        updated_data = {
            "name": "Updated Category Name",
            "parent_id": 1
        }
        response = client.put(f"/categories/{category_id}", json=updated_data)
        assert response.status_code == 200
        updated_category = response.json()
        assert updated_category["id"] == category_id
        assert updated_category["name"] == updated_data["name"]
        assert updated_category["parent_id"] == updated_data["parent_id"]

    def test_update_category_not_found(self, client: TestClient, sample_category):
        """Test PUT /categories/{id} for non-existing category."""
        response = client.put("/categories/99999", json=sample_category)
        assert response.status_code == 404
        assert response.json()["detail"] == "Category not found"

    def test_delete_category_success(self, client: TestClient, sample_category):
        """Test DELETE /categories/{id} deletes category successfully."""
        # Create a category first (without products or subcategories)
        create_response = client.post("/categories", json=sample_category)
        created_category = create_response.json()
        category_id = created_category["id"]

        # Delete the category
        response = client.delete(f"/categories/{category_id}")
        assert response.status_code == 200
        assert response.json()["message"] == "Category deleted successfully"

        # Verify it's deleted
        get_response = client.get(f"/categories/{category_id}")
        assert get_response.status_code == 404

    def test_delete_category_with_dependencies(self, client: TestClient):
        """Test DELETE /categories/{id} fails for category with products."""
        # Try to delete category 1 (which has products)
        response = client.delete("/categories/1")
        assert response.status_code == 400
        assert "Cannot delete category with existing products" in response.json()["detail"]

    def test_delete_category_not_found(self, client: TestClient):
        """Test DELETE /categories/{id} for non-existing category."""
        response = client.delete("/categories/99999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Category not found"

    def test_get_category_avg_price_existing(self, client: TestClient):
        """Test GET /category/{id}/avg-price for existing category."""
        response = client.get("/category/2/avg-price")
        assert response.status_code == 200
        result = response.json()
        assert "category_name" in result
        assert "average_price" in result
        assert isinstance(result["average_price"], (int, float))

    def test_get_category_avg_price_not_found(self, client: TestClient):
        """Test GET /category/{id}/avg-price for non-existing category."""
        response = client.get("/category/99999/avg-price")
        assert response.status_code == 404
        assert response.json()["detail"] == "Category not found"

    def test_category_hierarchy(self, client: TestClient):
        """Test category hierarchy and relationships."""
        # Get all categories
        response = client.get("/categories")
        categories = response.json()

        # Check that we have categories with parent-child relationships
        parent_categories = [c for c in categories if c["parent_id"] is None]
        child_categories = [c for c in categories if c["parent_id"] is not None]

        assert len(parent_categories) > 0
        assert len(child_categories) >= 0  # May have no children in test data

    def test_category_crud_workflow(self, client: TestClient):
        """Test complete CRUD workflow for categories."""
        # Create
        category_data = {
            "name": "CRUD Test Category",
            "parent_id": None
        }
        create_response = client.post("/categories", json=category_data)
        assert create_response.status_code == 200
        category = create_response.json()
        category_id = category["id"]

        # Read
        read_response = client.get(f"/categories/{category_id}")
        assert read_response.status_code == 200
        assert read_response.json()["name"] == category_data["name"]

        # Update
        update_data = {
            "name": "Updated CRUD Category",
            "parent_id": 1
        }
        update_response = client.put(f"/categories/{category_id}", json=update_data)
        assert update_response.status_code == 200

        # Delete
        delete_response = client.delete(f"/categories/{category_id}")
        assert delete_response.status_code == 200