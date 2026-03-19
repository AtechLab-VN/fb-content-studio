import os
import requests
import tempfile  # THÊM DÒNG NÀY - rất quan trọng
from dotenv import load_dotenv

load_dotenv()

FB_GRAPH_URL = "https://graph.facebook.com/v25.0/"

class FacebookService:
    def __init__(self):
        self.page_id = os.getenv("ID_PAGE_FB")
        self.access_token = os.getenv("ACCESS_TOKEN_FB")
        
        if not self.page_id or not self.access_token:
            raise ValueError("Missing PAGE_ID or ACCESS_TOKEN in environment variables")
    
    def post_image_only(self, image_path, message=""):
        """
        Đăng bài chỉ có ảnh (có thể kèm text ngắn)
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        with open(image_path, "rb") as image_file:
            files = {
                "source": image_file
            }
            data = {
                "access_token": self.access_token,
                "message": message
            }
            
            res = requests.post(
                f"{FB_GRAPH_URL}{self.page_id}/photos", 
                files=files, 
                data=data
            )
            
            if res.status_code != 200:
                raise Exception(f"FB upload failed: {res.status_code} - {res.text}")
            
            return res.json()
    
    def post_image_from_url(self, message, image_url):
        """
        Đăng ảnh từ URL
        """
        # Tải ảnh từ URL
        print(f"Downloading image from: {image_url}")
        r = requests.get(image_url)
        if r.status_code != 200:
            raise Exception(f"Failed to download image: {r.status_code}")
        
        # Tạo file tạm - ĐÃ SỬ DỤNG tempfile Ở ĐÂY
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
            tmp.write(r.content)
            tmp.flush()
            tmp_path = tmp.name
        
        try:
            # Upload lên Facebook
            result = self.post_image_only(tmp_path, message)
            return result
        finally:
            # Dọn dẹp
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
                print(f"Cleaned up temporary file: {tmp_path}")
    
    def post_text_only(self, message):
        """
        Đăng bài chỉ có text
        """
        data = {
            "access_token": self.access_token,
            "message": message
        }
        
        res = requests.post(f"{FB_GRAPH_URL}{self.page_id}/feed", data=data)
        
        if res.status_code != 200:
            raise Exception(f"FB post failed: {res.status_code} - {res.text}")
        
        return res.json()

# Hàm tiện ích để sử dụng trực tiếp không cần class
def post_image_from_url(message, image_url):
    """
    Hàm tiện ích để đăng ảnh từ URL
    """
    service = FacebookService()
    return service.post_image_from_url(message, image_url)

def post_text_only(message):
    """
    Hàm tiện ích để đăng text
    """
    service = FacebookService()
    return service.post_text_only(message)