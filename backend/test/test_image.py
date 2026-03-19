import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from app.main import app

client = TestClient(app)

def test_search_images_endpoint():
    # 🔹 mock search_images
    with patch("app.api.image.search_images") as mock_search:
        # 🔹 setup return của mock
        mock_search.return_value = [
            {"id": 1, "url": "http://example.com/image1.jpg"},
            {"id": 2, "url": "http://example.com/image2.jpg"}
        ]

        payload = {
            "topic": "Nature",
            "description": "Mountains",
            "provider": "unsplash",
            "per_page": 2
        }

        response = client.post("/images/search-images", json=payload)
        
        # 🔹 kiểm tra response
        assert response.status_code == 200
        data = response.json()
        assert data["query"] == "Nature Mountains"
        assert data["provider"] == "unsplash"
        assert data["count"] == 2
        assert data["results"] == mock_search.return_value

        # 🔹 kiểm tra mock đã được gọi đúng
        mock_search.assert_called_once_with(query="Nature Mountains", provider="unsplash", per_page=2)