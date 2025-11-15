import pytest
from fastapi.testclient import TestClient
from main import app

@pytest.fixture
def client():
    """Test client fixture."""
    return TestClient(app)

@pytest.fixture
def sample_product():
    """Sample product data for testing."""
    return {
        "name": "Test Product",
        "price": 9.99,
        "category_id": 1
    }

@pytest.fixture
def sample_category():
    """Sample category data for testing."""
    return {
        "name": "Test Category",
        "parent_id": None
    }

@pytest.fixture
def sample_category_with_parent():
    """Sample category with parent for testing."""
    return {
        "name": "Sub Category",
        "parent_id": 1
    }