import os
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator, Awaitable, Callable, Optional

from deepgram import AsyncDeepgramClient
from deepgram.core.events import EventType

# Khuyến nghị: chuyển sang env `DEEPGRAM_API_KEY` để không hard-code key.
DEEPGRAM_API_KEY = os.getenv(
    "DEEPGRAM_API_KEY",
    "5f3d5d37ca6e219231d710cc73d980946fe2a84a",
)


def _extract_transcript_from_message(message: Any) -> Optional[str]:
    """
    Tách transcript từ object Deepgram websocket message (chỉ có một số loại message mới có `channel`).
    """
    channel = getattr(message, "channel", None)
    if not channel:
        return None

    alternatives = getattr(channel, "alternatives", None)
    if not alternatives:
        return None

    transcript = getattr(alternatives[0], "transcript", None)
    if transcript:
        return str(transcript)
    return None


@asynccontextmanager
async def setup_live_deepgram(
    on_transcript_callback: Callable[[str], Awaitable[None] | None],
) -> AsyncIterator[Any]:
    """
    Mở WebSocket Deepgram Live và yield connection để caller gửi audio chunks.

    Trả về object có method `send_media(bytes)` (async) và hỗ trợ `.on(EventType.*, callback)`.
    """
    client = AsyncDeepgramClient(api_key=DEEPGRAM_API_KEY)

    async with client.listen.v1.connect(
        model="nova-2",
        language="vi",
        smart_format=True,
        interim_results=True,
        encoding="linear16",
        sample_rate=16000,
    ) as dg_conn:

        async def on_message(message: Any) -> None:
            transcript = None
            try:
                transcript = _extract_transcript_from_message(message)
            except Exception:
                transcript = None

            if transcript:
                # on_transcript_callback có thể là async hoặc sync; nếu sync thì không sao.
                res = on_transcript_callback(transcript)
                if hasattr(res, "__await__"):
                    await res

        dg_conn.on(EventType.MESSAGE, on_message)
        yield dg_conn


async def get_transcript_data(audio_path: str):
    """
    Dùng REST `/v1/listen` để transcribe audio đã ghi sẵn.
    Tránh phụ thuộc vào module `deepgram.clients.*` (SDK bạn đang dùng không có).
    """
    try:
        with open(audio_path, "rb") as f:
            buffer_data = f.read()

        # Deepgram REST API: POST https://api.deepgram.com/v1/listen?model=...&smart_format=...&language=...
        # Content-Type nên khớp loại audio đầu vào (file hiện tại được extract ra `.wav`).
        url = "https://api.deepgram.com/v1/listen"
        params = {"model": "nova-2", "smart_format": "true", "language": "vi"}
        headers = {
            "Authorization": f"Token {DEEPGRAM_API_KEY}",
            "Content-Type": "audio/wav",
        }

        import httpx

        async with httpx.AsyncClient(timeout=120) as http:
            resp = await http.post(url, params=params, headers=headers, content=buffer_data)

        resp.raise_for_status()
        data = resp.json()

        transcript = (
            data.get("results", {})
            .get("channels", [{}])[0]
            .get("alternatives", [{}])[0]
            .get("transcript")
        )

        # `words` chỉ có khi request bật tương ứng; nếu thiếu thì trả [].
        segments = (
            data.get("results", {})
            .get("channels", [{}])[0]
            .get("alternatives", [{}])[0]
            .get("words", [])
        )

        return {
            "full_transcript": transcript or "",
            "segments": segments or [],
        }
    except Exception as e:
        return {"error": str(e)}