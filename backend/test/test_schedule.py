import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.main import app
from datetime import datetime

client = TestClient(app)

def test_schedule_post_success():
    # 🔹 mock schedule_post trả về task callable
    mock_task = MagicMock()
    with patch("app.api.schedule.schedule_post", return_value=mock_task) as mock_schedule:
        payload = {
            "topic": "Tech",
            "description": "AI trends",
            "model": "gemini",
            "count": 2,
            "scheduled_time": "2026-03-20T10:00:00"
        }

        response = client.post("/schedule/post", json=payload)

        # 🔹 kiểm tra response
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["scheduled_time"] == payload["scheduled_time"]
        assert data["topic"] == "Tech"

        # 🔹 kiểm tra schedule_post được gọi đúng
        mock_schedule.assert_called_once_with(
            topic="Tech",
            description="AI trends",
            model="gemini",
            count=2,
            scheduled_time=datetime(2026, 3, 20, 10, 0)
        )

        # 🔹 kiểm tra task được thêm vào background
        # BackgroundTasks add_task không trả về, nhưng ta check mock_task vẫn callable
        assert callable(mock_task)

def test_schedule_post_invalid_time():
    payload = {
        "topic": "Tech",
        "description": "AI trends",
        "model": "gemini",
        "count": 2,
        "scheduled_time": "invalid-time"  # string invalid
    }

    response = client.post("/schedule/post", json=payload)
    assert response.status_code == 422


def test_schedule_post_value_error_with_valid_datetime():
    from unittest.mock import patch, MagicMock

    # payload datetime hợp lệ
    payload = {
        "topic": "Tech",
        "description": "AI trends",
        "model": "gemini",
        "count": 2,
        "scheduled_time": "2026-03-20T10:00:00"
    }

    # mock schedule_post raise ValueError
    with patch("app.api.schedule.schedule_post", side_effect=ValueError("Invalid schedule")):
        response = client.post("/schedule/post", json=payload)
        data = response.json()

        assert data["status"] == "error"
        assert data["message"] == "Invalid schedule"