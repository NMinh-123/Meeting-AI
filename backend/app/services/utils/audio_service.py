import os
try:
    from moviepy import VideoFileClip
except ImportError:
    from moviepy import VideoFileClip

def extract_audio(video_path: str, output_ext="wav"):
    """
    Tách âm thanh từ video. Ưu tiên wav cho STT.
    """
    if not os.path.exists(video_path):
        return None
        
    try:
        base_name = os.path.splitext(video_path)[0]
        audio_path = f"{base_name}.{output_ext}"
        
        with VideoFileClip(video_path) as video:
            # Codec pcm_s16le là định dạng 'sạch' nhất cho Deepgram
            video.audio.write_audiofile(
                audio_path, 
                codec='pcm_s16le', 
                fps=16000, 
                nbytes=2, 
                logger=None
            )
        return audio_path
    except Exception as e:
        print(f"❌ Lỗi MoviePy: {str(e)}")
        return None