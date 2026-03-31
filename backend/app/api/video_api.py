from fastapi import APIRouter, WebSocket
from app.services.external import assemblyai_service

router = APIRouter()


@router.websocket("/stream")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket từ frontend:
    - Nhận audio bytes (PCM 16kHz mono 16-bit)
    - Forward tới AssemblyAI và trả transcript realtime về cho client.
    """
    await websocket.accept()
    await assemblyai_service.stream_realtime_transcription(websocket)