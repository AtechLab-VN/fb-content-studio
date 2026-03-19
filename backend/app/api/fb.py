from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.fb_service import post_image_from_url, post_text_only  # Import functions

router = APIRouter()

class PostRequest(BaseModel):
    message: str
    image_url: str = None

@router.post("/post-fb")  # Đảm bảo endpoint này khớp với URL bạn gọi
async def post_fb(req: PostRequest):
    try:
        print(f"Received request: message={req.message}, image_url={req.image_url}")
        
        if req.image_url:
            # Đăng ảnh từ URL
            print("Posting image from URL...")
            result = post_image_from_url(req.message, req.image_url)
        else:
            # Đăng text thuần
            print("Posting text only...")
            result = post_text_only(req.message)
            
        print(f"Post successful: {result}")
        return {"success": True, "data": result}
        
    except Exception as e:
        print(f"Error posting to Facebook: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))