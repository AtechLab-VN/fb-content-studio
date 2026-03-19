from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.image import router as image_router
from app.api.content import router as content_router
from app.api.email import router as email_router
from app.api.schedule import router as schedule_router
from app.api.fb import router as fb_router

app = FastAPI()

# CORS: allow browser-based frontend to call the API (preflight OPTIONS).
# In production, restrict origins to your real domains.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:5000",
        "http://localhost:5000",
        "http://127.0.0.1:8000",
        "http://localhost:8000",
        "null",  # when opening index.html via file://
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(image_router)
app.include_router(content_router)
app.include_router(email_router)
app.include_router(schedule_router)
app.include_router(fb_router, prefix="/PostFB", tags=["facebook"])

@app.get("/")
def root():
    return {"message": "Image Search API running"}