"""Video analysis page: threaded processing + face detection + CNN inference."""
import os
import time
import threading
import cv2
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image

from modules.face_detection import FaceDetector, FaceTracker
from modules.expression_classifier import ExpressionClassifier
from utils.image_utils import preprocess_face


class VideoAnalysisPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="#111318")
        self.app = app
        self.processing = False
        self.paused = False
        self.cancelled = False
        self.worker = None
        self._last_pil_image = None

        self.detector = FaceDetector()
        self.classifier = ExpressionClassifier(self.app.model_utils)

        self._build()
        self.refresh_video()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(28, 10))
        ctk.CTkLabel(header, text="Video Analysis",
                     font=ctk.CTkFont(size=26, weight="bold"),
                     text_color="#F5F5F5").pack(side="left")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=30, pady=(10, 20))
        body.grid_columnconfigure(0, weight=2)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        # Left: live video
        left = ctk.CTkFrame(body, fg_color="#1E222B", corner_radius=14)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.video_lbl = ctk.CTkLabel(
            left, text="No video loaded",
            fg_color="#111318", corner_radius=10,
            width=680, height=460
        )
        self.video_lbl.pack(fill="both", expand=True, padx=16, pady=16)

        # Right: controls
        right = ctk.CTkFrame(body, fg_color="#1E222B", corner_radius=14)
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        ctk.CTkLabel(right, text="Configuration",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color="#F5F5F5").pack(anchor="w", padx=18, pady=(16, 8))

        ctk.CTkLabel(right, text="Frame sampling interval:",
                     text_color="#A1A1AA",
                     font=ctk.CTkFont(size=12)).pack(anchor="w", padx=18)
        self.interval_var = ctk.StringVar(value="Every 10th frame")
        ctk.CTkOptionMenu(
            right, values=["Every 5th frame", "Every 10th frame",
                           "Every 15th frame", "Every 30th frame"],
            variable=self.interval_var, width=220,
            fg_color="#252A35", button_color="#6366F1"
        ).pack(anchor="w", padx=18, pady=(0, 12))

        self.lbl_status = ctk.CTkLabel(right, text="Status: idle",
                                       text_color="#A1A1AA",
                                       font=ctk.CTkFont(size=12))
        self.lbl_status.pack(anchor="w", padx=18, pady=(4, 0))

        self.progress = ctk.CTkProgressBar(right, progress_color="#6366F1")
        self.progress.pack(fill="x", padx=18, pady=6)
        self.progress.set(0)

        self.lbl_stats = ctk.CTkLabel(right, text="Frame 0 / 0  ·  0 faces",
                                      text_color="#A1A1AA",
                                      font=ctk.CTkFont(size=12))
        self.lbl_stats.pack(anchor="w", padx=18, pady=(0, 12))

        self.btn_start = ctk.CTkButton(right, text="▶ Start Analysis", height=42,
                                       fg_color="#22C55E", hover_color="#16A34A",
                                       command=self.start_analysis)
        self.btn_start.pack(fill="x", padx=16, pady=4)
        self.btn_pause = ctk.CTkButton(right, text="⏸ Pause", height=42,
                                       fg_color="#F59E0B", hover_color="#D97706",
                                       state="disabled", command=self.toggle_pause)
        self.btn_pause.pack(fill="x", padx=16, pady=4)
        self.btn_cancel = ctk.CTkButton(right, text="⏹ Cancel", height=42,
                                        fg_color="#EF4444", hover_color="#B91C1C",
                                        state="disabled", command=self.cancel)
        self.btn_cancel.pack(fill="x", padx=16, pady=4)

    def refresh_video(self):
        path = self.app.current_video_path
        if not path:
            self.video_lbl.configure(text="No video loaded", image=None)
        else:
            self.video_lbl.configure(text="Ready to analyze", image=None)

    def _interval(self):
        return int(self.interval_var.get().split()[1].replace("th", ""))

    def _safe(self, fn, *a):
        try:
            self.after(0, fn, *a)
        except Exception:
            pass

    def _update_progress(self, pct, done, total, faces_count):
        self.progress.set(pct)
        self.lbl_stats.configure(
            text=f"Frame {done} / {total}  ·  {faces_count} faces"
        )

    def _update_status(self, text):
        self.lbl_status.configure(text=text)

    def _show_frame(self, bgr):
        # scale image down to fit the label
        label_w, label_h = 680, 460
        h, w = bgr.shape[:2]
        scale = min(label_w / w, label_h / h, 1.0)
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        if scale < 1.0:
            rgb = cv2.resize(rgb, (int(w * scale), int(h * scale)))
        pil = Image.fromarray(rgb)
        self._last_pil_image = ctk.CTkImage(light_image=pil, dark_image=pil, size=pil.size)
        self.video_lbl.configure(image=self._last_pil_image, text="")

    # ---------- Analysis ----------
    def start_analysis(self):
        path = self.app.current_video_path
        if not path:
            messagebox.showwarning("No video", "Please upload a video first.")
            return
        if not self.app.model_utils.model_exists():
            messagebox.showerror(
                "Model missing",
                "Trained model not found.\nRun `python train_model.py` first."
            )
            return
        try:
            self.classifier.ensure_ready()
        except Exception as e:
            messagebox.showerror("Model loading failed", str(e))
            return

        self.processing = True
        self.paused = False
        self.cancelled = False
        self.btn_start.configure(state="disabled")
        self.btn_pause.configure(state="normal")
        self.btn_cancel.configure(state="normal")

        self.worker = threading.Thread(target=self._run_analysis,
                                       args=(path,), daemon=True)
        self.worker.start()

    def toggle_pause(self):
        self.paused = not self.paused
        self.btn_pause.configure(text="▶ Resume" if self.paused else "⏸ Pause")

    def cancel(self):
        self.cancelled = True
        self._update_status("Cancelling…")

    def _run_analysis(self, path):
        cap = cv2.VideoCapture(path)
        if not cap.isOpened():
            self._safe(self._finish_error, "Cannot open video")
            return

        fps = cap.get(cv2.CAP_PROP_FPS) or 30
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        interval = self._interval()
        tracker = FaceTracker()
        preds = []
        faces_total = 0
        unique_ids = set()
        frame_idx = 0
        start_time = time.time()

        try:
            while not self.cancelled:
                if self.paused:
                    time.sleep(0.05)
                    continue

                ok, frame = cap.read()
                if not ok:
                    break

                frame_idx += 1
                if frame_idx % interval != 0:
                    if total and frame_idx % 5 == 0:
                        self._safe(self._update_progress,
                                   min(1.0, frame_idx / total), frame_idx, total,
                                   faces_total)
                    continue

                boxes = self.detector.detect(frame)
                tracked = tracker.update(boxes)

                for face_id, (x, y, w, h) in tracked:
                    face = frame[y:y + h, x:x + w]
                    if face.size == 0:
                        continue
                    try:
                        expr, conf, _ = self.classifier.classify_face(face)
                    except Exception:
                        continue

                    faces_total += 1
                    unique_ids.add(face_id)
                    timestamp = frame_idx / fps if fps else 0
                    preds.append({
                        "frame_number": frame_idx,
                        "timestamp": timestamp,
                        "face_id": face_id,
                        "expression": expr,
                        "confidence": conf,
                    })

                    color = (99, 102, 241)  # accent
                    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
                    label = f"ID {face_id}: {expr} {conf:.0%}"
                    cv2.rectangle(frame, (x, y - 22), (x + w, y), color, -1)
                    cv2.putText(frame, label, (x + 4, y - 6),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                                (245, 245, 245), 1, cv2.LINE_AA)

                self._safe(self._show_frame, frame)
                self._safe(self._update_progress,
                           min(1.0, frame_idx / total) if total else 0,
                           frame_idx, total, faces_total)
                self._safe(self._update_status,
                           f"Analyzing… {frame_idx}/{total}")

            # === persist results ===
            duration = time.time() - start_time
            if self.cancelled:
                self._safe(self._finish_cancelled)
                return
            self._save_and_finish(path, preds, faces_total, unique_ids, duration, cap, fps)
        except Exception as e:
            self._safe(self._finish_error, str(e))
        finally:
            cap.release()

    def _save_and_finish(self, path, preds, faces_total, unique_ids, duration, cap, fps):
        # Build distribution
        dist = {}
        for p in preds:
            dist[p["expression"]] = dist.get(p["expression"], 0) + 1
        most = max(dist.items(), key=lambda x: x[1])[0] if dist else "N/A"
        avg_conf = (sum(p["confidence"] for p in preds) / len(preds)) if preds else 0.0
        video_dur = (cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps) if fps else 0

        analysis_id = self.app.db.add_analysis(
            os.path.basename(path), path, video_dur,
            frames_analyzed=len(set(p["frame_number"] for p in preds)),
            total_faces=faces_total,
            unique_faces=len(unique_ids),
            most_common=most,
            avg_confidence=avg_conf,
            distribution=dist,
            status="completed",
        )
        self.app.db.add_predictions(analysis_id, [
            (p["frame_number"], p["timestamp"], p["face_id"],
             p["expression"], p["confidence"]) for p in preds
        ])
        self.app.last_analysis_id = analysis_id
        self._safe(self._finish_success, analysis_id, faces_total)

    # ---------- UI finalization ----------
    def _finish_success(self, analysis_id, faces_total):
        self.processing = False
        self.btn_start.configure(state="normal")
        self.btn_pause.configure(state="disabled", text="⏸ Pause")
        self.btn_cancel.configure(state="disabled")
        self.progress.set(1.0)
        self._update_status(f"Complete · {faces_total} face detections saved")
        if "dashboard" in self.app.pages:
            self.app.pages["dashboard"].refresh()
        messagebox.showinfo("Analysis complete",
                            "Analysis completed successfully.\n"
                            "Opening results page…")
        self.app.show_page("results")

    def _finish_cancelled(self):
        self.processing = False
        self.btn_start.configure(state="normal")
        self.btn_pause.configure(state="disabled", text="⏸ Pause")
        self.btn_cancel.configure(state="disabled")
        self._update_status("Cancelled")

    def _finish_error(self, msg):
        self.processing = False
        self.btn_start.configure(state="normal")
        self.btn_pause.configure(state="disabled", text="⏸ Pause")
        self.btn_cancel.configure(state="disabled")
        self._update_status(f"Error: {msg}")
        messagebox.showerror("Analysis error", msg)

    def shutdown(self):
        self.cancelled = True