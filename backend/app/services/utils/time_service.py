def format_timestamp(seconds: float):
    """
    Chuyển đổi giây sang định dạng HH:MM:SS
    Ví dụ: 65.5 -> 00:01:05
    """
    secs = int(seconds)
    mins = secs // 60
    hours = mins // 60
    return f"{hours:02}:{mins%60:02}:{secs%60:02}"

def format_srt_time(seconds: float):
    """Định dạng chuẩn cho file SRT (HH:MM:SS,mmm)"""
    millis = int((seconds % 1) * 1000)
    secs = int(seconds)
    mins = secs // 60
    hours = mins // 60
    return f"{hours:02}:{mins%60:02}:{secs%60:02},{millis:03}"