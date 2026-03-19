from fastapi import APIRouter
from app.schemas.common import ContentRequest
from app.services.content_service import generate_content

router = APIRouter(prefix="/content", tags=["Content"])


@router.post("/")
def create_content(req: ContentRequest):
    content = generate_content(
        topic=req.topic,
        description=req.description,
        model=req.model,
        count=req.count
    )

    return {
        "topic": req.topic,
        "model": req.model,
        "count": req.count,
        "contents": content
    }