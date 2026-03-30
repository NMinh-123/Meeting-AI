# app/api/video_api.py
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.external import deepgram_service

router = APIRouter()

@router.websocket("/stream")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    # Hàm này sẽ chạy mỗi khi Deepgram có chữ mới
    async def send_to_frontend(text: str):
        # Gửi text ngược lại cho trình duyệt qua WebSocket
        await websocket.send_json({"type": "transcript", "data": text})

    # 1. Kết nối với Deepgram (context manager sẽ tự đóng websocket Deepgram)
    async with deepgram_service.setup_live_deepgram(send_to_frontend) as dg_conn:
        try:
            while True:
                # 2. Nhận mẩu âm thanh (audio chunk) từ Micro người dùng
                data = await websocket.receive_bytes()

                # 3. Đẩy ngay sang Deepgram để dịch
                await dg_conn.send_media(data)
        except WebSocketDisconnect:
            print("Đã ngắt kết nối.")