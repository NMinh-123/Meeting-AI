# app/services/meeting_service.py
import os
from app.services.utils import audio_service, file_service, time_service
from app.services.external import deepgram_service

async def analyze_meeting_video(video_path: str):
    """
    Quy trình xử lý: Tách âm thanh -> Chuyển đổi STT (Deepgram) -> Dọn dẹp -> Trả kết quả.
    """
    
    # 1. Tách âm thanh (WAV)
    # Sử dụng audio_service để lấy file âm thanh chất lượng cao (pcm_s16le) phù hợp cho AI
    print(f"--- [Step 1] Đang tách âm thanh từ: {video_path} ---")
    audio_path = audio_service.extract_audio(video_path, output_ext="wav")
    
    if not audio_path:
        return {
            "transcript": "Lỗi: Hệ thống không thể tách âm thanh từ video này.",
            "segments": [],
            "status": "failed"
        }

    # 2. Gửi lên Deepgram để lấy toàn bộ Transcript và danh sách Segments (phụ đề)
    # Hàm này trả về: {"full_transcript": "...", "segments": [...]}
    print(f"--- [Step 2] Đang xử lý AI với Deepgram: {audio_path} ---")
    res = await deepgram_service.get_transcript_data(audio_path)
    
    # 3. Dọn dẹp file âm thanh tạm thời
    # Sử dụng file_service để quản lý tập trung việc xóa file, tránh lỗi file không tồn tại
    file_service.cleanup_file(audio_path)

    # 4. Kiểm tra lỗi từ phía Deepgram Service
    if "error" in res:
        return {
            "transcript": f"Lỗi xử lý AI: {res['error']}",
            "segments": [],
            "status": "failed"
        }

    # 5. Trả về kết quả cuối cùng cho API
    # 'full_transcript' dùng để hiển thị nội dung tóm tắt
    # 'segments' dùng để hiển thị phụ đề chạy theo thời gian
    transcript_text = res.get("full_transcript", "")
    
    if not transcript_text and not res.get("segments"):
        transcript_text = "[Không tìm thấy giọng nói trong video]"

    return {
        "transcript": transcript_text,
        "segments": res.get("segments", []),
        "status": "completed"
    }