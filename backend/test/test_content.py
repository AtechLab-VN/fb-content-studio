import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from app.main import app

client = TestClient(app)

def test_create_content_endpoint():
    # 🔹 mock generate_content
    with patch("app.api.content.generate_content") as mock_generate:
        mock_generate.return_value = [
            "Generated content 1",
            "Generated content 2"
        ]

        payload = {
            "topic": "Tech",
            "description": "AI advancements",
            "model": "gemini",
            "count": 2
        }

        response = client.post("/content/", json=payload)
        
        # 🔹 check response
        assert response.status_code == 200
        data = response.json()
        assert data["topic"] == "Tech"
        assert data["model"] == "gemini"
        assert data["count"] == 2
        assert data["contents"] == mock_generate.return_value

        # 🔹 check mock call
        mock_generate.assert_called_once_with(
            topic="Tech",
            description="AI advancements",
            model="gemini",
            count=2
        )