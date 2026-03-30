import asyncio

async def process_live_frame(frame_data: bytes):
    """Xử lý Deep Learning trên từng frame ảnh."""
    # Giả lập xử lý model CV (như nhận diện người trong phòng họp)
    await asyncio.sleep(0.05) 
    
    return {
        "person_count": 1,
        "is_active": True
    }