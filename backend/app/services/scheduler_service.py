import time
from datetime import datetime
from app.services.content_service import generate_content
from app.services.fb_service import post_image_from_url, post_text_only

# Lưu lịch tạm trong RAM để có thể hủy trước khi chạy
scheduled_posts: list[dict] = []


def _next_id(prefix: str) -> str:
    return f"{prefix}-{int(datetime.now().timestamp() * 1000)}"


def post_content_task(job_id: str, topic, description, model, count):
    """Generate và post content (simulated)."""
    job = next((j for j in scheduled_posts if j.get("id") == job_id), None)
    if not job or job.get("cancelled"):
        print(f"⏹ [CANCELLED] job {job_id} (content)")
        return

    contents = generate_content(topic, description, model, count)
    for i, c in enumerate(contents):
        print(f"🗓 [POSTED] {datetime.now()} - Bài {i+1}/{count} :\n{c}\n")


def schedule_post(topic, description, model, count, scheduled_time):
    """Tạo lịch generate content (không post Facebook)."""
    now = datetime.now()
    delay = (scheduled_time - now).total_seconds()
    if delay <= 0:
        raise ValueError("Scheduled time must be in the future")

    job_id = _next_id("content")

    def delayed_task():
        time.sleep(delay)
        post_content_task(job_id, topic, description, model, count)

    scheduled_posts.append({
        "id": job_id,
        "type": "content",
        "topic": topic,
        "description": description,
        "model": model,
        "count": count,
        "scheduled_time": scheduled_time,
        "cancelled": False,
    })

    return job_id, delayed_task


def schedule_facebook_post(message: str, image_url: str | None, scheduled_time: datetime):
    """Hẹn giờ đăng Facebook thật (dùng Graph API thông qua fb_service)."""
    now = datetime.now()
    delay = (scheduled_time - now).total_seconds()
    if delay <= 0:
        raise ValueError("Scheduled time must be in the future")

    job_id = _next_id("fb")

    def delayed_task():
        time.sleep(delay)
        job = next((j for j in scheduled_posts if j.get("id") == job_id), None)
        if not job or job.get("cancelled"):
            print(f"⏹ [CANCELLED] job {job_id} (facebook)")
            return

        if image_url:
            res = post_image_from_url(message, image_url)
        else:
            res = post_text_only(message)
        print(f"✅ [FB POSTED] {datetime.now()} - {res}")

    scheduled_posts.append({
        "id": job_id,
        "type": "facebook",
        "message": message,
        "image_url": image_url,
        "scheduled_time": scheduled_time,
        "cancelled": False,
    })

    return job_id, delayed_task


def cancel_scheduled(job_id: str) -> bool:
    """Đánh dấu một lịch hẹn là cancelled; delayed_task sẽ kiểm tra trước khi chạy."""
    for job in scheduled_posts:
        if job.get("id") == job_id:
            job["cancelled"] = True
            return True
    return False