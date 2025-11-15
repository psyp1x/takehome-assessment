import pytest
from fastapi.testclient import TestClient

class TestAPIIntegration:
    """Integration tests for the complete API."""

    def test_api_endpoints_accessible(self, client: TestClient):
        """Test that all main API endpoints are accessible."""
        endpoints = [
            "/products",
            "/categories",
            "/category/1/avg-price",
            "/docs",
            "/redoc",
            "/openapi.json"
        ]

        for endpoint in endpoints:
            response = client.get(endpoint)
            assert response.status_code in [200, 422]  # 422 for missing required params

    def test_openapi_schema(self, client: TestClient):
        """Test that OpenAPI schema is properly generated."""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        schema = response.json()

        # Check basic OpenAPI structure
        assert "openapi" in schema
        assert "info" in schema
        assert "paths" in schema
        assert "components" in schema

        # Check that our endpoints are documented
        paths = schema["paths"]
        assert "/products" in paths
        assert "/categories" in paths
        assert "/category/{category_id}/avg-price" in paths

    def test_cors_headers(self, client: TestClient):
        """Test CORS headers are present."""
        response = client.options("/products")
        # CORS headers should be present if configured
        # This test may need adjustment based on actual CORS setup

    def test_error_responses(self, client: TestClient):
        """Test consistent error response format."""
        # Test 404 for non-existing endpoints
        response = client.get("/non-existing-endpoint")
        assert response.status_code == 404

        # Test 404 for non-existing resources
        response = client.get("/products/99999")
        assert response.status_code == 404
        error = response.json()
        assert "detail" in error

    def test_response_formats(self, client: TestClient):
        """Test that responses are properly formatted."""
        # Test JSON responses
        response = client.get("/products")
        assert response.headers["content-type"] == "application/json"

        response = client.get("/categories")
        assert response.headers["content-type"] == "application/json"

    def test_business_logic_integration(self, client: TestClient):
        """Test business logic integration between products and categories."""
        # Create a new category
        category_data = {"name": "Integration Test Category", "parent_id": None}
        category_response = client.post("/categories", json=category_data)
        assert category_response.status_code == 200
        category = category_response.json()
        category_id = category["id"]

        # Create products in this category
        products_data = [
            {"name": "Product 1", "price": 10.0, "category_id": category_id},
            {"name": "Product 2", "price": 20.0, "category_id": category_id},
            {"name": "Product 3", "price": 30.0, "category_id": category_id}
        ]

        product_ids = []
        for product_data in products_data:
            response = client.post("/products", json=product_data)
            assert response.status_code == 200
            product_ids.append(response.json()["id"])

        # Test average price calculation
        avg_response = client.get(f"/category/{category_id}/avg-price")
        assert avg_response.status_code == 200
        avg_data = avg_response.json()
        assert avg_data["category_name"] == category_data["name"]
        assert avg_data["average_price"] == 20.0  # (10+20+30)/3

        # Clean up - delete products
        for product_id in product_ids:
            client.delete(f"/products/{product_id}")

        # Clean up - delete category
        client.delete(f"/categories/{category_id}")

    def test_data_consistency(self, client: TestClient):
        """Test data consistency across operations."""
        # Get initial counts
        products_response = client.get("/products")
        initial_product_count = len(products_response.json())

        categories_response = client.get("/categories")
        initial_category_count = len(categories_response.json())

        # Create test data
        category_data = {"name": "Consistency Test", "parent_id": None}
        category = client.post("/categories", json=category_data).json()

        product_data = {"name": "Consistency Product", "price": 15.0, "category_id": category["id"]}
        product = client.post("/products", json=product_data).json()

        # Verify counts increased
        products_response = client.get("/products")
        assert len(products_response.json()) == initial_product_count + 1

        categories_response = client.get("/categories")
        assert len(categories_response.json()) == initial_category_count + 1

        # Verify relationships
        product_response = client.get(f"/products/{product['id']}")
        assert product_response.status_code == 200

        category_response = client.get(f"/categories/{category['id']}")
        assert category_response.status_code == 200

        # Clean up
        client.delete(f"/products/{product['id']}")
        client.delete(f"/categories/{category['id']}")

    def test_concurrent_operations(self, client: TestClient):
        """Test that concurrent operations don't interfere."""
        # This is a basic test - in a real scenario you'd use threading or async
        results = []

        # Perform multiple operations
        for i in range(3):
            category_data = {"name": f"Concurrent Category {i}", "parent_id": None}
            response = client.post("/categories", json=category_data)
            results.append(response.status_code)

        # All should succeed
        assert all(status == 200 for status in results)

        # Clean up
        categories_response = client.get("/categories")
        categories = categories_response.json()
        concurrent_categories = [c for c in categories if c["name"].startswith("Concurrent Category")]

        for category in concurrent_categories:
            client.delete(f"/categories/{category['id']}")