"""
Facial Expression Classification System
Main application entry point.
"""
import os
import sys
import customtkinter as ctk
from PIL import Image
from tkinter import messagebox

from database.database import Database
from utils.model_utils import ModelUtils

# Page modules
from modules.dashboard import DashboardPage
from modules.video_upload import VideoUploadPage
from modules.video_analysis import VideoAnalysisPage
from modules.results import ResultsPage
from modules.analytics import AnalyticsPage
from modules.history import HistoryPage
from modules.reports import ReportsPage
from modules.settings import SettingsPage


APP_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(APP_DIR, "assets")
ICONS_DIR = os.path.join(ASSETS_DIR, "icons")
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")
MODELS_DIR = os.path.join(APP_DIR, "models")
EXPORTS_DIR = os.path.join(APP_DIR, "exports")

for _d in [ASSETS_DIR, ICONS_DIR, IMAGES_DIR, FONTS_DIR, MODELS_DIR,
           EXPORTS_DIR, os.path.join(EXPORTS_DIR, "csv"),
           os.path.join(EXPORTS_DIR, "pdf"), os.path.join(EXPORTS_DIR, "videos")]:
    os.makedirs(_d, exist_ok=True)


class FacialExpressionApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Facial Expression Classification System")
        self.geometry("1400x860")
        self.minsize(1200, 750)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.db = Database()
        self.model_utils = ModelUtils(MODELS_DIR)

        self.current_video_path = None
        self.last_analysis_id = None
        self.current_page = None
        self.pages = {}

        self.configure(fg_color="#111318")
        self._build_sidebar()
        self._build_content_area()
        self.show_page("dashboard")
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ---------- Layout ----------
    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=240, corner_radius=0,
                                    fg_color="#181B22")
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        title = ctk.CTkLabel(self.sidebar, text="😊 ZaBir HaSan",
                             font=ctk.CTkFont(size=22, weight="bold"),
                             text_color="#F5F5F5")
        title.pack(pady=(30, 6), padx=20, anchor="w")

        subtitle = ctk.CTkLabel(self.sidebar, text="Facial Expression Analysis",
                                font=ctk.CTkFont(size=11), text_color="#A1A1AA")
        subtitle.pack(padx=20, anchor="w", pady=(0, 24))

        self.nav_buttons = {}
        items = [
            ("dashboard", "🏠  Dashboard"),
            ("upload", "📤  Video Upload"),
            ("analysis", "🎯  Video Analysis"),
            ("results", "📊  Results"),
            ("analytics", "📈  Analytics"),
            ("history", "🕘  History"),
            ("reports", "📄  Reports"),
            ("settings", "⚙️  Settings"),
        ]
        for key, label in items:
            btn = ctk.CTkButton(
                self.sidebar, text=label, anchor="w", height=44,
                font=ctk.CTkFont(size=14),
                fg_color="transparent", hover_color="#252A35",
                text_color="#E4E4E7", corner_radius=10, border_width=0,
                command=lambda k=key: self.show_page(k)
            )
            btn.pack(fill="x", padx=14, pady=3)
            self.nav_buttons[key] = btn

        # Model status indicator at bottom
        status_frame = ctk.CTkFrame(self.sidebar, fg_color="#1E222B", corner_radius=12)
        status_frame.pack(side="bottom", fill="x", padx=14, pady=18)

        model_ok = self.model_utils.model_exists()
        status_color = "#22C55E" if model_ok else "#EF4444"
        status_text = "Model Loaded" if model_ok else "Model Missing"

        self.model_status_dot = ctk.CTkLabel(
            status_frame, text="●", font=ctk.CTkFont(size=18),
            text_color=status_color
        )
        self.model_status_dot.pack(side="left", padx=(12, 4), pady=10)

        self.model_status_lbl = ctk.CTkLabel(
            status_frame, text=status_text,
            font=ctk.CTkFont(size=12), text_color="#F5F5F5"
        )
        self.model_status_lbl.pack(side="left", pady=10)

        if not model_ok:
            warn = ctk.CTkLabel(
                self.sidebar,
                text="⚠ Train model first:\npython train_model.py",
                font=ctk.CTkFont(size=10), text_color="#F59E0B",
                justify="left"
            )
            warn.pack(side="bottom", padx=18, pady=(0, 6), anchor="w")

    def _build_content_area(self):
        self.content = ctk.CTkFrame(self, fg_color="#111318", corner_radius=0)
        self.content.pack(side="right", fill="both", expand=True)

    # ---------- Navigation ----------
    def show_page(self, key: str):
        # highlight active nav button
        for k, btn in self.nav_buttons.items():
            btn.configure(fg_color="#252A35" if k == key else "transparent")

        if self.current_page is not None:
            self.current_page.pack_forget()

        page = self._get_page(key)
        page.pack(fill="both", expand=True)
        self.current_page = page

    def _get_page(self, key: str):
        if key in self.pages:
            page = self.pages[key]
            if hasattr(page, "refresh"):
                page.refresh()
            return page

        factories = {
            "dashboard": lambda: DashboardPage(self.content, self),
            "upload": lambda: VideoUploadPage(self.content, self),
            "analysis": lambda: VideoAnalysisPage(self.content, self),
            "results": lambda: ResultsPage(self.content, self),
            "analytics": lambda: AnalyticsPage(self.content, self),
            "history": lambda: HistoryPage(self.content, self),
            "reports": lambda: ReportsPage(self.content, self),
            "settings": lambda: SettingsPage(self.content, self),
        }
        page = factories[key]()
        self.pages[key] = page
        return page

    # ---------- Utilities ----------
    def set_current_video(self, path: str):
        self.current_video_path = path
        # invalidate results pages that depend on new video
        for k in ["analysis"]:
            if k in self.pages and hasattr(self.pages[k], "refresh_video"):
                self.pages[k].refresh_video()

    def notify_model_status(self):
        ok = self.model_utils.model_exists()
        color = "#22C55E" if ok else "#EF4444"
        text = "Model Loaded" if ok else "Model Missing"
        self.model_status_dot.configure(text_color=color)
        self.model_status_lbl.configure(text=text)

    def _on_close(self):
        if hasattr(self.current_page, "shutdown"):
            try:
                self.current_page.shutdown()
            except Exception:
                pass
        self.destroy()
        sys.exit(0)


if __name__ == "__main__":
    app = FacialExpressionApp()
    app.mainloop()