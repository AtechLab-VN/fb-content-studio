from pydantic import BaseModel, EmailStr
from fastapi import APIRouter
from app.services.image_service import search_images
from app.services.email_service import send_email

router = APIRouter(prefix="/email", tags=["Email"])

class ImageRequest(BaseModel):
    topic: str
    description: str
    provider: str = "unsplash"
    per_page: int = 5
    email: EmailStr

@router.post("/email")
async def search(req: ImageRequest):
    query = f"{req.topic} {req.description}"

    results = search_images(
        query=query,
        provider=req.provider,
        per_page=req.per_page
    )

    # 🔥 nội dung email
    email_content = f"""
    <h3>Yêu cầu đăng bài của bạn đã được xử lý</h3>
    <p><b>Query:</b> {query}</p>
    <p><b>Provider:</b> {req.provider}</p>
    <p><b>Số ảnh:</b> {len(results) if isinstance(results, list) else 0}</p>
    """

    # 🔥 gửi email (async)
    await send_email(req.email, email_content)

    return {
        "message": "Search thành công, email đã được gửi!",
        "results": results
    }