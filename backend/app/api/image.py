from fastapi import APIRouter
from pydantic import BaseModel, Field
from app.services.image_service import search_images

router = APIRouter(prefix="/images", tags=["Images"])

class ImageRequest(BaseModel):
    topic: str
    description: str
    provider: str = "unsplash"
    per_page: int = Field(default=5, ge=1, le=30)  # 🔥 giới hạn 1–30

@router.post("/search-images")
def search(req: ImageRequest):
    query = f"{req.topic} {req.description}"

    results = search_images(
        query=query,
        provider=req.provider,
        per_page=req.per_page   # 🔥 thêm dòng này
    )

    return {
        "query": query,
        "provider": req.provider,
        "count": len(results) if isinstance(results, list) else 0,
        "results": results
    }