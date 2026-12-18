"""Video metadata and frame iteration helpers."""
import os
import cv2


SUPPORTED_EXTS = (".mp4", ".avi", ".mov", ".mkv")


def is_supported_video(path: str) -> bool:
    return os.path.isfile(path) and path.lower().endswith(SUPPORTED_EXTS)


def get_video_info(path: str) -> dict:
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise ValueError("Cannot open video")
    try:
        fps = cap.get(cv2.CAP_PROP_FPS) or 0.0
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        duration = (total / fps) if fps > 0 else 0.0
        return {
            "path": path,
            "filename": os.path.basename(path),
            "size_bytes": os.path.getsize(path),
            "fps": round(fps, 2),
            "frames": total,
            "width": w,
            "height": h,
            "duration": round(duration, 2),
        }
    finally:
        cap.release()


def read_first_frame(path: str, max_width: int = 480):
    cap = cv2.VideoCapture(path)
    try:
        ok, frame = cap.read()
        if not ok:
            return None
        h, w = frame.shape[:2]
        if w > max_width:
            scale = max_width / w
            frame = cv2.resize(frame, (int(w * scale), int(h * scale)))
        return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    finally:
        cap.release()


def human_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def format_time(seconds: float) -> str:
    seconds = int(seconds)
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"