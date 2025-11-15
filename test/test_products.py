import pytest
from fastapi.testclient import TestClient

class TestProductsAPI:
    """Test suite for Products API endpoints."""

    def test_get_all_products(self, client: TestClient):
        """Test GET /products returns all products."""
        response = client.get("/products")
        assert response.status_code == 200
        products = response.json()
        assert isinstance(products, list)
        assert len(products) > 0

        # Check product structure
        product = products[0]
        assert "product" in product
        assert "price" in product
        assert isinstance(product["price"], (int, float))

    def test_get_product_by_id_existing(self, client: TestClient):
        """Test GET /products/{id} for existing product."""
        # First get all products to find a valid ID
        response = client.get("/products")
        products = response.json()
        assert len(products) > 0

        # Get the first product's details (we need to get by ID)
        # Since the current endpoint returns simplified data, let's create a product first
        product_data = {
            "name": "Test Product for ID",
            "price": 15.99,
            "category_id": 1
        }
        create_response = client.post("/products", json=product_data)
        assert create_response.status_code == 200
        created_product = create_response.json()
        product_id = created_product["id"]

        # Now test getting by ID
        response = client.get(f"/products/{product_id}")
        assert response.status_code == 200
        product = response.json()
        assert product["product"] == product_data["name"]
        assert product["price"] == product_data["price"]

    def test_get_product_by_id_not_found(self, client: TestClient):
        """Test GET /products/{id} for non-existing product."""
        response = client.get("/products/99999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Product not found"

    def test_create_product_success(self, client: TestClient, sample_product):
        """Test POST /products creates a new product successfully."""
        response = client.post("/products", json=sample_product)
        assert response.status_code == 200
        product = response.json()
        assert product["name"] == sample_product["name"]
        assert product["price"] == sample_product["price"]
        assert product["category_id"] == sample_product["category_id"]
        assert "id" in product

    def test_create_product_invalid_data(self, client: TestClient):
        """Test POST /products with invalid data."""
        # Test empty name
        invalid_product = {
            "name": "",  # Empty name should fail validation
            "price": 9.99,
            "category_id": 1
        }
        response = client.post("/products", json=invalid_product)
        assert response.status_code == 422  # Validation error

        # Test negative price
        invalid_product = {
            "name": "Test Product",
            "price": -5.0,  # Negative price should fail validation
            "category_id": 1
        }
        response = client.post("/products", json=invalid_product)
        assert response.status_code == 422  # Validation error

        # Test invalid category_id (this will fail at database level)
        invalid_product = {
            "name": "Test Product",
            "price": 9.99,
            "category_id": 999  # Non-existing category
        }
        response = client.post("/products", json=invalid_product)
        assert response.status_code == 400  # Bad request due to invalid category
        assert "Invalid category_id" in response.json()["detail"]

    def test_update_product_success(self, client: TestClient, sample_product):
        """Test PUT /products/{id} updates product successfully."""
        # Create a product first
        create_response = client.post("/products", json=sample_product)
        created_product = create_response.json()
        product_id = created_product["id"]

        # Update the product
        updated_data = {
            "name": "Updated Product Name",
            "price": 19.99,
            "category_id": 2
        }
        response = client.put(f"/products/{product_id}", json=updated_data)
        assert response.status_code == 200
        updated_product = response.json()
        assert updated_product["id"] == product_id
        assert updated_product["name"] == updated_data["name"]
        assert updated_product["price"] == updated_data["price"]
        assert updated_product["category_id"] == updated_data["category_id"]

    def test_update_product_not_found(self, client: TestClient, sample_product):
        """Test PUT /products/{id} for non-existing product."""
        response = client.put("/products/99999", json=sample_product)
        assert response.status_code == 404
        assert response.json()["detail"] == "Product not found"

    def test_delete_product_success(self, client: TestClient, sample_product):
        """Test DELETE /products/{id} deletes product successfully."""
        # Create a product first
        create_response = client.post("/products", json=sample_product)
        created_product = create_response.json()
        product_id = created_product["id"]

        # Delete the product
        response = client.delete(f"/products/{product_id}")
        assert response.status_code == 200
        assert response.json()["message"] == "Product deleted successfully"

        # Verify it's deleted
        get_response = client.get(f"/products/{product_id}")
        assert get_response.status_code == 404

    def test_delete_product_not_found(self, client: TestClient):
        """Test DELETE /products/{id} for non-existing product."""
        response = client.delete("/products/99999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Product not found"

    def test_product_crud_workflow(self, client: TestClient):
        """Test complete CRUD workflow for products."""
        # Create
        product_data = {
            "name": "CRUD Test Product",
            "price": 25.50,
            "category_id": 1
        }
        create_response = client.post("/products", json=product_data)
        assert create_response.status_code == 200
        product = create_response.json()
        product_id = product["id"]

        # Read
        read_response = client.get(f"/products/{product_id}")
        assert read_response.status_code == 200
        assert read_response.json()["product"] == product_data["name"]

        # Update
        update_data = {
            "name": "Updated CRUD Product",
            "price": 30.00,
            "category_id": 2
        }
        update_response = client.put(f"/products/{product_id}", json=update_data)
        assert update_response.status_code == 200

        # Delete
        delete_response = client.delete(f"/products/{product_id}")
        assert delete_response.status_code == 200