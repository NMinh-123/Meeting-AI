import os
import uuid

UPLOAD_DIR = "temp_uploads"

def ensure_upload_dir():
    """Đảm bảo thư mục lưu trữ tồn tại."""
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)

def generate_unique_path(filename: str):
    """Tạo đường dẫn duy nhất để không bị ghi đè file cũ."""
    ensure_upload_dir()
    ext = os.path.splitext(filename)[1]
    unique_name = f"{uuid.uuid4()}{ext}"
    return os.path.join(UPLOAD_DIR, unique_name)

def cleanup_file(file_path: str):
    """Xóa file sau khi xử lý xong để giải phóng bộ nhớ."""
    if file_path and os.path.exists(file_path):
        try:
            os.remove(file_path)
            print(f"🗑️ Đã dọn dẹp: {file_path}")
        except Exception as e:
            print(f"⚠️ Không thể xóa file: {e}")