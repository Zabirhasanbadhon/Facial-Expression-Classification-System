"""Simple embedded video player using OpenCV + Pillow (supports play/pause/stop)."""
import cv2
import customtkinter as ctk
from PIL import Image


class VideoPlayer(ctk.CTkFrame):
    def __init__(self, parent, max_w=520, max_h=320):
        super().__init__(parent, fg_color="#181B22", corner_radius=12)
        self.max_w, self.max_h = max_w, max_h
        self.cap = None
        self.playing = False
        self._after_id = None
        self._ctk_image = None

        self.display = ctk.CTkLabel(self, text="No video loaded",
                                    fg_color="#111318", corner_radius=8,
                                    width=max_w, height=max_h)
        self.display.pack(padx=10, pady=(10, 6))

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=10, pady=(0, 10))
        self.btn_play = ctk.CTkButton(bar, text="▶ Play", width=90,
                                      fg_color="#6366F1", hover_color="#8B5CF6",
                                      command=self.toggle_play)
        self.btn_play.pack(side="left", padx=4)
        ctk.CTkButton(bar, text="⏹ Stop", width=90,
                      fg_color="#252A35", hover_color="#3A4050",
                      command=self.stop).pack(side="left", padx=4)

    def load(self, path):
        self.stop()
        self.cap = cv2.VideoCapture(path)
        if not self.cap.isOpened():
            self.cap = None
            self.display.configure(text="Cannot open video", image=None)
            return
        self._show_next()

    def _show_next(self):
        if not self.cap:
            return
        ok, frame = self.cap.read()
        if not ok:
            self.stop()
            return
        self._render(frame)

    def _render(self, bgr):
        h, w = bgr.shape[:2]
        scale = min(self.max_w / w, self.max_h / h, 1.0)
        img = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        if scale < 1.0:
            img = cv2.resize(img, (int(w * scale), int(h * scale)))
        pil = Image.fromarray(img)
        self._ctk_image = ctk.CTkImage(light_image=pil, dark_image=pil, size=pil.size)
        self.display.configure(image=self._ctk_image, text="")

    def toggle_play(self):
        if not self.cap:
            return
        self.playing = not self.playing
        self.btn_play.configure(text="⏸ Pause" if self.playing else "▶ Play")
        if self.playing:
            self._tick()

    def _tick(self):
        if not self.playing or not self.cap:
            return
        self._show_next()
        self._after_id = self.after(40, self._tick)

    def stop(self):
        self.playing = False
        self.btn_play.configure(text="▶ Play")
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None
        if self.cap:
            self.cap.release()
            self.cap = None

    def shutdown(self):
        self.stop()