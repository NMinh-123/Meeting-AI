from fastapi import APIRouter, UploadFile, File
from typing import Dict, Any
# Xóa import Controller vì đã có import cụ thể bên dưới
from app.controllers import pre_record_controller

router = APIRouter()

@router.post("/pre-record")
async def process_prerecorded_video(file: UploadFile = File(...)) -> Dict[str, Any]:
    # Gọi xuống controller để kích hoạt chuỗi AI
    result = await pre_record_controller.process_uploaded_file(file)
    return result