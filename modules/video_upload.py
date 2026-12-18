"""Video upload page with metadata display and preview."""
import os
import cv2
import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image

from utils.video_utils import (is_supported_video, get_video_info,
                               read_first_frame, human_size, format_time)


class VideoUploadPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="#111318")
        self.app = app
        self.video_info = None
        self._preview_img = None
        self._build()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(28, 10))
        ctk.CTkLabel(header, text="Video Upload",
                     font=ctk.CTkFont(size=26, weight="bold"),
                     text_color="#F5F5F5").pack(side="left")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=30, pady=(10, 20))
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        # Left: upload / drop area
        left = ctk.CTkFrame(body, fg_color="#1E222B", corner_radius=14)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.preview_lbl = ctk.CTkLabel(
            left, text="📁\n\nClick 'Browse Video' or drop a file here\n\n"
                       "Supported: MP4, AVI, MOV, MKV",
            font=ctk.CTkFont(size=14), text_color="#A1A1AA",
            fg_color="#181B22", corner_radius=12,
            width=400, height=280, justify="center"
        )
        self.preview_lbl.pack(fill="both", expand=True, padx=16, pady=16)

        btn_row = ctk.CTkFrame(left, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(0, 16))
        ctk.CTkButton(btn_row, text="Browse Video", height=40,
                      fg_color="#6366F1", hover_color="#8B5CF6",
                      command=self._browse).pack(side="left", padx=(0, 8))
        self.btn_remove = ctk.CTkButton(btn_row, text="Remove", height=40,
                                        fg_color="#EF4444", hover_color="#B91C1C",
                                        state="disabled", command=self._remove)
        self.btn_remove.pack(side="left", padx=4)
        self.btn_replace = ctk.CTkButton(btn_row, text="Replace", height=40,
                                         fg_color="#252A35", hover_color="#3A4050",
                                         state="disabled", command=self._browse)
        self.btn_replace.pack(side="left", padx=4)

        # Right: metadata + continue
        right = ctk.CTkFrame(body, fg_color="#1E222B", corner_radius=14)
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        ctk.CTkLabel(right, text="Video Information",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color="#F5F5F5").pack(anchor="w", padx=18, pady=(16, 6))
        self.info_frame = ctk.CTkScrollableFrame(right, fg_color="transparent")
        self.info_frame.pack(fill="both", expand=True, padx=8, pady=4)
        self._render_info_placeholder()

        self.btn_continue = ctk.CTkButton(
            right, text="🎯  Continue to Analysis", height=44,
            fg_color="#8B5CF6", hover_color="#7C3AED",
            state="disabled", command=lambda: self.app.show_page("analysis"))
        self.btn_continue.pack(fill="x", padx=16, pady=16)

    # ---------- Rendering ----------
    def _render_info_placeholder(self):
        for w in self.info_frame.winfo_children():
            w.destroy()
        ctk.CTkLabel(self.info_frame, text="No video selected.",
                     text_color="#A1A1AA").pack(pady=20)

    def _render_info(self):
        for w in self.info_frame.winfo_children():
            w.destroy()
        rows = [
            ("Filename", self.video_info["filename"]),
            ("File size", human_size(self.video_info["size_bytes"])),
            ("Duration", format_time(self.video_info["duration"])),
            ("FPS", str(self.video_info["fps"])),
            ("Resolution", f"{self.video_info['width']} × {self.video_info['height']}"),
            ("Total frames", str(self.video_info["frames"])),
        ]
        for k, v in rows:
            row = ctk.CTkFrame(self.info_frame, fg_color="#252A35", corner_radius=8)
            row.pack(fill="x", pady=3)
            ctk.CTkLabel(row, text=k, text_color="#A1A1AA",
                         font=ctk.CTkFont(size=12)).pack(side="left", padx=12, pady=8)
            ctk.CTkLabel(row, text=str(v), text_color="#F5F5F5",
                         font=ctk.CTkFont(size=12, weight="bold")).pack(side="right", padx=12)

    # ---------- Actions ----------
    def _browse(self):
        path = filedialog.askopenfilename(
            title="Select a video",
            filetypes=[("Video files", "*.mp4 *.avi *.mov *.mkv"),
                       ("All files", "*.*")]
        )
        if not path:
            return
        self._load_video(path)

    def _load_video(self, path):
        if not is_supported_video(path):
            messagebox.showerror("Unsupported file",
                                 "Please select an MP4, AVI, MOV or MKV video.")
            return
        try:
            info = get_video_info(path)
        except Exception as e:
            messagebox.showerror("Invalid video", f"Cannot read video:\n{e}")
            return
        if info["frames"] == 0 or info["fps"] == 0:
            messagebox.showerror("Invalid video", "Video contains no readable frames.")
            return

        self.video_info = info
        self._render_info()
        self.app.set_current_video(path)

        frame_rgb = read_first_frame(path)
        if frame_rgb is not None:
            img = Image.fromarray(frame_rgb)
            # scale to fit preview_lbl
            max_w, max_h = 560, 320
            w, h = img.size
            scale = min(max_w / w, max_h / h, 1.0)
            img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
            self._preview_img = ctk.CTkImage(light_image=img, dark_image=img,
                                             size=img.size)
            self.preview_lbl.configure(image=self._preview_img, text="")

        self.btn_remove.configure(state="normal")
        self.btn_replace.configure(state="normal")
        self.btn_continue.configure(state="normal")
        messagebox.showinfo("Video loaded",
                            f"Loaded {info['filename']}\n"
                            f"{info['frames']} frames · {format_time(info['duration'])}")

    def _remove(self):
        self.video_info = None
        self._preview_img = None
        self.preview_lbl.configure(
            image=None,
            text="📁\n\nClick 'Browse Video' to select a file\n\n"
                 "Supported: MP4, AVI, MOV, MKV"
        )
        self.btn_remove.configure(state="disabled")
        self.btn_replace.configure(state="disabled")
        self.btn_continue.configure(state="disabled")
        self.app.set_current_video(None)
        self._render_info_placeholder()