"""History page: browse, search, delete prior analyses."""
import customtkinter as ctk
from tkinter import messagebox


class HistoryPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="#111318")
        self.app = app
        self._build()
        self.refresh()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(28, 10))
        ctk.CTkLabel(header, text="Analysis History",
                     font=ctk.CTkFont(size=26, weight="bold"),
                     text_color="#F5F5F5").pack(side="left")
        ctk.CTkButton(header, text="🗑 Delete All History",
                      fg_color="#EF4444", hover_color="#B91C1C",
                      command=self._delete_all).pack(side="right")

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=30, pady=(4, 4))
        self.search = ctk.CTkEntry(bar, placeholder_text="Search by filename…",
                                   width=320, height=34)
        self.search.pack(side="left")
        ctk.CTkButton(bar, text="Search", width=90, height=34,
                      fg_color="#6366F1", hover_color="#8B5CF6",
                      command=self.refresh).pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Clear", width=90, height=34,
                      fg_color="#252A35", hover_color="#3A4050",
                      command=self._clear).pack(side="left", padx=6)

        table = ctk.CTkFrame(self, fg_color="#1E222B", corner_radius=14)
        table.pack(fill="both", expand=True, padx=30, pady=(4, 20))
        self.scroll = ctk.CTkScrollableFrame(table, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=10, pady=10)

    def refresh(self):
        for w in self.scroll.winfo_children():
            w.destroy()
        search_text = self.search.get().strip() or None
        rows = self.app.db.get_analyses(search=search_text)
        if not rows:
            ctk.CTkLabel(self.scroll, text="No history matches.",
                         text_color="#A1A1AA").pack(pady=40)
            return
        header = ctk.CTkFrame(self.scroll, fg_color="#252A35", corner_radius=8)
        header.pack(fill="x", pady=(0, 4))
        cols = ["ID", "Video", "Date", "Faces", "Most Common", "Status", "Actions"]
        widths = [50, 240, 170, 70, 120, 100, 160]
        for c, w in zip(cols, widths):
            ctk.CTkLabel(header, text=c, width=w, anchor="w",
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color="#F5F5F5").pack(side="left", padx=8, pady=8)

        for i, r in enumerate(rows):
            bg = "#252A35" if i % 2 == 0 else "#1E222B"
            f = ctk.CTkFrame(self.scroll, fg_color=bg, corner_radius=6)
            f.pack(fill="x", pady=1)
            ctk.CTkLabel(f, text=str(r["id"]), width=50, anchor="w",
                         text_color="#F5F5F5").pack(side="left", padx=8, pady=6)
            ctk.CTkLabel(f, text=r["video_name"], width=240, anchor="w",
                         text_color="#F5F5F5").pack(side="left", padx=8)
            ctk.CTkLabel(f, text=r["analysis_date"], width=170, anchor="w",
                         text_color="#A1A1AA").pack(side="left", padx=8)
            ctk.CTkLabel(f, text=str(r["total_faces"]), width=70, anchor="w",
                         text_color="#F5F5F5").pack(side="left", padx=8)
            ctk.CTkLabel(f, text=str(r["most_common"]), width=120, anchor="w",
                         text_color="#F5F5F5").pack(side="left", padx=8)
            ctk.CTkLabel(f, text=r["status"], width=100, anchor="w",
                         text_color="#22C55E").pack(side="left", padx=8)
            actions = ctk.CTkFrame(f, fg_color="transparent", width=160)
            actions.pack(side="left", padx=4)
            ctk.CTkButton(actions, text="Open", width=70, height=26,
                          fg_color="#6366F1", hover_color="#8B5CF6",
                          command=lambda rid=r["id"]: self._open(rid)).pack(side="left", padx=2)
            ctk.CTkButton(actions, text="Delete", width=70, height=26,
                          fg_color="#EF4444", hover_color="#B91C1C",
                          command=lambda rid=r["id"]: self._delete_one(rid)).pack(side="left", padx=2)

    def _open(self, rid):
        self.app.last_analysis_id = rid
        self.app.show_page("results")

    def _delete_one(self, rid):
        if messagebox.askyesno("Confirm", "Delete this analysis?"):
            self.app.db.delete_analysis(rid)
            if self.app.last_analysis_id == rid:
                self.app.last_analysis_id = None
            self.refresh()

    def _delete_all(self):
        if messagebox.askyesno("Confirm",
                               "Delete ALL history?\nThis cannot be undone."):
            self.app.db.delete_all()
            self.app.last_analysis_id = None
            self.refresh()

    def _clear(self):
        self.search.delete(0, "end")
        self.refresh()