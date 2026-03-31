import json
import asyncio
from typing import Any, Dict
from urllib.parse import urlencode

import websockets
from fastapi import WebSocket, WebSocketDisconnect


# CẢNH BÁO: key đang được hard-code, không nên commit/public repo.
ASSEMBLYAI_API_KEY = "42a4ef4e63154c2abce90ab593a9e227"

API_ENDPOINT_BASE_URL = "wss://streaming.assemblyai.com/v3/ws"
CONNECTION_PARAMS: Dict[str, Any] = {
    "sample_rate": 16000,
    "speech_model": "u3-rt-pro",
}
API_ENDPOINT = f"{API_ENDPOINT_BASE_URL}?{urlencode(CONNECTION_PARAMS)}"


async def stream_realtime_transcription(websocket: WebSocket) -> None:
    """
    Nhận audio bytes từ client WebSocket (frontend) và forward sang AssemblyAI,
    đồng thời trả transcript realtime về cho client.
    """

    # Kết nối WebSocket tới AssemblyAI
    async with websockets.connect(
        API_ENDPOINT,
        extra_headers={"Authorization": ASSEMBLYAI_API_KEY},
    ) as aai_ws:

        async def forward_audio_to_assemblyai() -> None:
            try:
                while True:
                    data = await websocket.receive_bytes()
                    await aai_ws.send(data)
            except WebSocketDisconnect:
                # Client frontend đóng -> gửi Terminate cho AssemblyAI rồi kết thúc
                try:
                    await aai_ws.send(json.dumps({"type": "Terminate"}))
                except Exception:
                    pass
            except Exception as e:
                print(f"[AssemblyAI] Lỗi khi nhận audio từ client: {e}")
                try:
                    await aai_ws.send(json.dumps({"type": "Terminate"}))
                except Exception:
                    pass

        async def forward_transcript_to_client() -> None:
            try:
                async for message in aai_ws:
                    try:
                        data = json.loads(message)
                    except json.JSONDecodeError:
                        continue

                    msg_type = data.get("type")

                    if msg_type == "Begin":
                        # Có thể gửi thông tin session cho frontend nếu cần
                        await websocket.send_json(
                            {
                                "type": "assemblyai_session",
                                "id": data.get("id"),
                                "expires_at": data.get("expires_at"),
                            }
                        )
                    elif msg_type == "Turn":
                        transcript = data.get("transcript", "") or ""
                        end_of_turn = data.get("end_of_turn", False)
                        await websocket.send_json(
                            {
                                "type": "transcript",
                                "data": transcript,
                                "end_of_turn": end_of_turn,
                            }
                        )
                    elif msg_type == "Termination":
                        await websocket.send_json(
                            {
                                "type": "assemblyai_termination",
                                "audio_duration_seconds": data.get(
                                    "audio_duration_seconds", 0
                                ),
                                "session_duration_seconds": data.get(
                                    "session_duration_seconds", 0
                                ),
                            }
                        )
                        break
            except Exception as e:
                print(f"[AssemblyAI] Lỗi khi nhận message từ AssemblyAI: {e}")

        await asyncio.gather(
            forward_audio_to_assemblyai(),
            forward_transcript_to_client(),
        )

