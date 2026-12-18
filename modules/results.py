"""Results page: view last analysis with a searchable predictions table."""
import customtkinter as ctk
from tkinter import messagebox


class ResultsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="#111318")
        self.app = app
        self.analysis = None
        self.predictions = []
        self._build()
        self.refresh()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(28, 10))
        ctk.CTkLabel(header, text="Analysis Results",
                     font=ctk.CTkFont(size=26, weight="bold"),
                     text_color="#F5F5F5").pack(side="left")
        self.lbl_title = ctk.CTkLabel(header, text="",
                                      text_color="#A1A1AA",
                                      font=ctk.CTkFont(size=12))
        self.lbl_title.pack(side="left", padx=16)

        # Summary bar
        self.summary = ctk.CTkFrame(self, fg_color="#1E222B", corner_radius=14)
        self.summary.pack(fill="x", padx=30, pady=8)
        self.summary.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
        self.summary_widgets = []
        for i, label in enumerate(["Frames", "Total Faces", "Unique Faces",
                                    "Most Common", "Avg Conf"]):
            f = ctk.CTkFrame(self.summary, fg_color="transparent")
            f.grid(row=0, column=i, padx=8, pady=12, sticky="nsew")
            ctk.CTkLabel(f, text=label, text_color="#A1A1AA",
                         font=ctk.CTkFont(size=11)).pack()
            v = ctk.CTkLabel(f, text="—", text_color="#F5F5F5",
                             font=ctk.CTkFont(size=18, weight="bold"))
            v.pack()
            self.summary_widgets.append(v)

        # Search bar
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=30, pady=(6, 4))
        self.search_entry = ctk.CTkEntry(bar, placeholder_text="Search expression…",
                                         width=280, height=34)
        self.search_entry.pack(side="left")
        ctk.CTkButton(bar, text="Search", width=90, height=34,
                      fg_color="#6366F1", hover_color="#8B5CF6",
                      command=self._apply_filter).pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Clear", width=90, height=34,
                      fg_color="#252A35", hover_color="#3A4050",
                      command=self._clear_filter).pack(side="left", padx=6)

        # Table
        table_wrap = ctk.CTkFrame(self, fg_color="#1E222B", corner_radius=14)
        table_wrap.pack(fill="both", expand=True, padx=30, pady=(4, 20))
        self.table_scroll = ctk.CTkScrollableFrame(table_wrap, fg_color="transparent")
        self.table_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        # Header row
        self._render_header()
        self.rows_frame = ctk.CTkFrame(self.table_scroll, fg_color="transparent")
        self.rows_frame.pack(fill="x")

    def _render_header(self):
        h = ctk.CTkFrame(self.table_scroll, fg_color="#252A35", corner_radius=8)
        h.pack(fill="x", pady=(0, 4))
        cols = ["Frame", "Timestamp", "Face ID", "Expression", "Confidence"]
        widths = [80, 130, 100, 200, 130]
        for c, w in zip(cols, widths):
            ctk.CTkLabel(h, text=c, width=w, anchor="w",
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color="#F5F5F5").pack(side="left", padx=10, pady=8)

    def refresh(self):
        aid = self.app.last_analysis_id
        if not aid:
            rows = self.app.db.get_analyses(limit=1)
            aid = rows[0]["id"] if rows else None
        if not aid:
            self._render_empty()
            return
        analysis = self.app.db.get_analysis(aid)
        if not analysis:
            self._render_empty()
            return
        self.analysis = analysis
        self.predictions = self.app.db.get_predictions(aid)
        self.lbl_title.configure(
            text=f"{analysis['video_name']} · {analysis['analysis_date']}"
        )
        self.summary_widgets[0].configure(text=str(analysis["frames_analyzed"]))
        self.summary_widgets[1].configure(text=str(analysis["total_faces"]))
        self.summary_widgets[2].configure(text=str(analysis["unique_faces"]))
        self.summary_widgets[3].configure(text=str(analysis["most_common"]))
        self.summary_widgets[4].configure(
            text=f"{analysis['avg_confidence']:.1%}" if analysis["avg_confidence"] else "0%"
        )
        self._render_rows(self.predictions)

    def _render_empty(self):
        for w in self.rows_frame.winfo_children():
            w.destroy()
        ctk.CTkLabel(self.rows_frame, text="No analyses available.\nRun an analysis first.",
                     text_color="#A1A1AA").pack(pady=40)

    def _render_rows(self, rows):
        for w in self.rows_frame.winfo_children():
            w.destroy()
        if not rows:
            ctk.CTkLabel(self.rows_frame, text="No predictions.",
                         text_color="#A1A1AA").pack(pady=20)
            return
        for i, r in enumerate(rows):
            bg = "#252A35" if i % 2 == 0 else "#1E222B"
            f = ctk.CTkFrame(self.rows_frame, fg_color=bg, corner_radius=6)
            f.pack(fill="x", pady=1)
            vals = [
                str(r["frame_number"]),
                f"{r['timestamp']:.2f}s",
                f"ID {r['face_id']}",
                r["expression"],
                f"{r['confidence']:.2%}",
            ]
            widths = [80, 130, 100, 200, 130]
            for v, w in zip(vals, widths):
                ctk.CTkLabel(f, text=v, width=w, anchor="w",
                             text_color="#F5F5F5",
                             font=ctk.CTkFont(size=11)).pack(side="left", padx=10, pady=6)

    def _apply_filter(self):
        if not self.predictions:
            return
        q = self.search_entry.get().strip().lower()
        filtered = [r for r in self.predictions if q in r["expression"].lower()] if q else self.predictions
        self._render_rows(filtered)

    def _clear_filter(self):
        self.search_entry.delete(0, "end")
        self._render_rows(self.predictions)