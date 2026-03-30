# app/main.py
from fastapi import FastAPI
# Import 2 file router bạn vừa tạo từ thư mục app/api
from app.api import pre_record_api, video_api 

app = FastAPI(
    title="Backend API", 
    description="Hệ thống Backend xử lý Video Stream và Pre-record cho nền tảng AI Meeting Assistant",
    version="1.0.0"
)

# 1. Gắn router cho nhánh xử lý video quay sẵn (Upload)
app.include_router(
    pre_record_api.router, 
    prefix="/api/v1/video", 
    tags=["Pre-record Operations"]
)

# 2. Gắn router cho nhánh xử lý video trực tiếp (WebSocket)
app.include_router(
    video_api.router, 
    prefix="/api/v1/video", 
    tags=["Streaming Operations"]
)

# Endpoint kiểm tra sức khỏe của server
@app.get("/")
async def root():
    return {"message": "Hệ thống Backend đang hoạt động ổn định!"}