"""Report export page (CSV + PDF)."""
import os
from datetime import datetime
import customtkinter as ctk
from tkinter import filedialog, messagebox

from utils.report_utils import export_csv, export_pdf


class ReportsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="#111318")
        self.app = app
        self._build()
        self.refresh()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(28, 10))
        ctk.CTkLabel(header, text="Reports",
                     font=ctk.CTkFont(size=26, weight="bold"),
                     text_color="#F5F5F5").pack(side="left")

        info = ctk.CTkFrame(self, fg_color="#1E222B", corner_radius=14)
        info.pack(fill="x", padx=30, pady=10)
        self.lbl_info = ctk.CTkLabel(info, text="", text_color="#F5F5F5",
                                     justify="left", anchor="w",
                                     font=ctk.CTkFont(size=12))
        self.lbl_info.pack(anchor="w", padx=18, pady=14)

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=30, pady=10)
        ctk.CTkButton(row, text="📄  Export CSV", height=44,
                      fg_color="#6366F1", hover_color="#8B5CF6",
                      command=self.export_csv).pack(side="left", padx=6)
        ctk.CTkButton(row, text="📕  Export PDF", height=44,
                      fg_color="#8B5CF6", hover_color="#7C3AED",
                      command=self.export_pdf).pack(side="left", padx=6)

    def refresh(self):
        aid = self.app.last_analysis_id
        if not aid:
            rows = self.app.db.get_analyses(limit=1)
            aid = rows[0]["id"] if rows else None
        if not aid:
            self.lbl_info.configure(text="No analyses available to report.")
            self._aid = None
            return
        self._aid = aid
        a = self.app.db.get_analysis(aid)
        self.lbl_info.configure(text=(
            f"Selected analysis: #{aid}\n"
            f"Video: {a['video_name']}\n"
            f"Date: {a['analysis_date']}\n"
            f"Faces: {a['total_faces']}  ·  Most common: {a['most_common']}"
        ))

    def _current(self):
        if not self._aid:
            return None, None
        return self.app.db.get_analysis(self._aid), self.app.db.get_predictions(self._aid)

    def export_csv(self):
        a, p = self._current()
        if not a:
            messagebox.showwarning("No data", "No analysis selected.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")],
            initialdir=os.path.join(self.app.__dict__.get("exports_dir", ""),
                                     "exports", "csv"),
            initialfile=f"report_{a['id']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )
        if not path:
            return
        try:
            export_csv(a, p, path)
            messagebox.showinfo("Export complete", f"Saved to:\n{path}")
        except Exception as e:
            messagebox.showerror("Export failed", str(e))

    def export_pdf(self):
        a, p = self._current()
        if not a:
            messagebox.showwarning("No data", "No analysis selected.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
            initialfile=f"report_{a['id']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        if not path:
            return
        try:
            export_pdf(a, p, path)
            messagebox.showinfo("Export complete", f"Saved to:\n{path}")
        except Exception as e:
            messagebox.showerror("Export failed", str(e))