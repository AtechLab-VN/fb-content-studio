import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
from app.main import app

client = TestClient(app)

@pytest.mark.asyncio
@patch("app.api.email.send_email", new_callable=AsyncMock)
@patch("app.api.email.search_images")
async def test_email_endpoint(mock_search, mock_send_email):
    # 🔹 setup mock return
    mock_search.return_value = [{"id": 1, "url": "http://example.com/image.jpg"}]
    mock_send_email.return_value = None  # send_email là async

    payload = {
        "topic": "Nature",
        "description": "Mountains",
        "provider": "unsplash",
        "per_page": 3,
        "email": "test@example.com"
    }

    response = client.post("/email/email", json=payload)
    
    # 🔹 kiểm tra response
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Search thành công, email đã được gửi!"
    assert len(data["results"]) == 1

    # 🔹 kiểm tra các function đã được gọi đúng
    mock_search.assert_called_once_with(query="Nature Mountains", provider="unsplash", per_page=3)
    mock_send_email.assert_awaited_once()