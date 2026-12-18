
import customtkinter as ctk


class Card(ctk.CTkFrame):
    def __init__(self, parent, title, value, accent="#6366F1"):
        super().__init__(parent, fg_color="#1E222B", corner_radius=14)
        bar = ctk.CTkFrame(self, fg_color=accent, height=4, corner_radius=2)
        bar.pack(fill="x", padx=16, pady=(16, 8))
        ctk.CTkLabel(self, text=title, font=ctk.CTkFont(size=12),
                     text_color="#A1A1AA").pack(anchor="w", padx=16)
        self.val = ctk.CTkLabel(self, text=value,
                                font=ctk.CTkFont(size=28, weight="bold"),
                                text_color="#F5F5F5")
        self.val.pack(anchor="w", padx=16, pady=(2, 16))

    def set(self, value):
        self.val.configure(text=str(value))


class DashboardPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="#111318")
        self.app = app
        self._build()
        self.refresh()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(28, 10))
        ctk.CTkLabel(header, text="Dashboard",
                     font=ctk.CTkFont(size=26, weight="bold"),
                     text_color="#F5F5F5").pack(side="left")
        ctk.CTkButton(header, text="📤  Analyze New Video", height=40,
                      fg_color="#6366F1", hover_color="#8B5CF6",
                      command=lambda: self.app.show_page("upload")).pack(side="right")

        self.cards_row = ctk.CTkFrame(self, fg_color="transparent")
        self.cards_row.pack(fill="x", padx=30, pady=(8, 16))
        self.cards_row.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.card_sessions = Card(self.cards_row, "Total Sessions", "0")
        self.card_sessions.grid(row=0, column=0, padx=6, sticky="nsew")
        self.card_faces = Card(self.cards_row, "Faces Detected", "0", "#8B5CF6")
        self.card_faces.grid(row=0, column=1, padx=6, sticky="nsew")
        self.card_frames = Card(self.cards_row, "Frames Analyzed", "0", "#22C55E")
        self.card_frames.grid(row=0, column=2, padx=6, sticky="nsew")
        self.card_top = Card(self.cards_row, "Most Common", "N/A", "#F59E0B")
        self.card_top.grid(row=0, column=3, padx=6, sticky="nsew")

        # Recent + status
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        row.grid_columnconfigure(0, weight=2)
        row.grid_columnconfigure(1, weight=1)
        row.grid_rowconfigure(0, weight=1)

        recent = ctk.CTkFrame(row, fg_color="#1E222B", corner_radius=14)
        recent.grid(row=0, column=0, padx=(0, 8), sticky="nsew")
        ctk.CTkLabel(recent, text="Recent Analyses",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color="#F5F5F5").pack(anchor="w", padx=18, pady=(16, 10))
        self.recent_box = ctk.CTkScrollableFrame(recent, fg_color="transparent")
        self.recent_box.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        status = ctk.CTkFrame(row, fg_color="#1E222B", corner_radius=14)
        status.grid(row=0, column=1, padx=(8, 0), sticky="nsew")
        ctk.CTkLabel(status, text="Application Status",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color="#F5F5F5").pack(anchor="w", padx=18, pady=(16, 10))
        self.status_lbl = ctk.CTkLabel(status, text="",
                                       font=ctk.CTkFont(size=13),
                                       text_color="#A1A1AA", justify="left")
        self.status_lbl.pack(anchor="w", padx=18, pady=6)

    def refresh(self):
        stats = self.app.db.get_stats()
        self.card_sessions.set(stats["total_sessions"])
        self.card_faces.set(stats["total_faces"])
        self.card_frames.set(stats["total_frames"])
        self.card_top.set(stats["most_common"])

        for w in self.recent_box.winfo_children():
            w.destroy()
        recents = self.app.db.get_analyses(limit=8)
        if not recents:
            ctk.CTkLabel(self.recent_box, text="No analyses yet.",
                         text_color="#A1A1AA").pack(pady=20)
        else:
            for r in recents:
                f = ctk.CTkFrame(self.recent_box, fg_color="#252A35", corner_radius=8)
                f.pack(fill="x", pady=3)
                ctk.CTkLabel(f, text=f"🎬  {r['video_name']}",
                             text_color="#F5F5F5",
                             font=ctk.CTkFont(size=12, weight="bold"),
                             anchor="w").pack(side="left", padx=10, pady=8)
                ctk.CTkLabel(f, text=f"{r['most_common']}  ·  {r['total_faces']} faces",
                             text_color="#A1A1AA",
                             font=ctk.CTkFont(size=11)).pack(side="left", padx=6)
                ctk.CTkLabel(f, text=r['analysis_date'],
                             text_color="#A1A1AA",
                             font=ctk.CTkFont(size=10)).pack(side="right", padx=10)

        model_ok = self.app.model_utils.model_exists()
        dot = "🟢" if model_ok else "🔴"
        self.status_lbl.configure(text=(
            f"{dot}  Model: {'Loaded' if model_ok else 'Missing (train first)'}\n"
            f"💾  Database: {self.app.db.path}\n"
            f"📁  Videos: {len(recents)} recent sessions"
        ))