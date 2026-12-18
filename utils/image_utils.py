"""Image conversion helpers for CustomTkinter + Pillow."""
import cv2
import numpy as np
from PIL import Image


def bgr_to_pil(bgr):
    return Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))


def rgb_to_pil(rgb):
    return Image.fromarray(rgb)


def pil_fit(img: Image.Image, max_w: int, max_h: int) -> Image.Image:
    w, h = img.size
    scale = min(max_w / w, max_h / h, 1.0)
    if scale < 1.0:
        img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    return img


def preprocess_face(face_bgr: np.ndarray, size=48) -> np.ndarray:
    gray = cv2.cvtColor(face_bgr, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, (size, size))
    arr = resized.astype("float32") / 255.0
    return arr.reshape(1, size, size, 1)