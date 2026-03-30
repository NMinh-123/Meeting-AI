# app/controllers/video_controller.py

async def process_stream_frame(frame_data: bytes):
    """
    Hàm này nhận từng frame ảnh (dạng bytes) từ WebSocket, kiểm tra và gọi AI phân tích.
    """
    # 1. Validate: Kiểm tra xem frame có rỗng không
    if not frame_data:
        return {"error": "Dữ liệu frame rỗng"}

    # 2. Tiền xử lý (Nếu cần)
    # Ví dụ: Resize ảnh, chuyển đổi hệ màu trước khi đưa vào model

    # 3. GỌI TẦNG SERVICE (Model Computer Vision)
    # Ví dụ: result = await vision_service.detect_objects(frame_data)
    
    # 4. Trả kết quả về cho API (Tạm thời giả lập)
    return f"Đã nhận và xử lý thành công 1 frame có kích thước {len(frame_data)} bytes"