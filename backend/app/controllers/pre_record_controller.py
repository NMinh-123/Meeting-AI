import os
from fastapi import UploadFile, HTTPException
from app.services import meeting_service # Đảm bảo đã có file này

UPLOAD_DIR = "temp_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

async def process_uploaded_file(file: UploadFile):
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    # Bước 1: Lưu file video vào thư mục tạm
    try:
        with open(file_path, "wb") as buffer:
            while content := await file.read(1024 * 1024):
                buffer.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi lưu file: {str(e)}")

    # Bước 2: GỌI SERVICE để tách âm thanh và chạy Deepgram STT
    # Đây chính là bước then chốt để có phần text
    ai_result = await meeting_service.analyze_meeting_video(file_path)

    # Bước 3: Trả về kết quả cuối cùng bao gồm cả Transcript
    return {
        "status": "success",
        "message": f"Xử lý thành công file {file.filename}",
        "file_info": {
            "size_mb": round(os.path.getsize(file_path) / (1024 * 1024), 2),
            "path": file_path
        },
        "ai_analysis": ai_result # Phần text nằm ở đây
    }