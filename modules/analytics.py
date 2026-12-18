"""Analytics with Matplotlib charts based on real data."""
import io
import customtkinter as ctk
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from PIL import Image

THEME = "#1E222B"
TEXT = "#F5F5F5"
COLORS = ["#6366F1", "#8B5CF6", "#22C55E", "#F59E0B",
          "#EF4444", "#06B6D4", "#F472B6"]


class AnalyticsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="#111318")
        self.app = app
        self.analysis = None
        self.preds = []
        self._build()
        self.refresh()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(28, 10))
        ctk.CTkLabel(header, text="Analytics & Visualization",
                     font=ctk.CTkFont(size=26, weight="bold"),
                     text_color="#F5F5F5").pack(side="left")

        self.chart_container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.chart_container.pack(fill="both", expand=True, padx=20, pady=10)

    def refresh(self):
        aid = self.app.last_analysis_id
        if not aid:
            rows = self.app.db.get_analyses(limit=1)
            aid = rows[0]["id"] if rows else None
        for w in self.chart_container.winfo_children():
            w.destroy()
        if not aid:
            ctk.CTkLabel(self.chart_container, text="No data available.",
                         text_color="#A1A1AA").pack(pady=40)
            return
        self.analysis = self.app.db.get_analysis(aid)
        self.preds = self.app.db.get_predictions(aid)
        if not self.preds:
            ctk.CTkLabel(self.chart_container, text="No predictions to visualize.",
                         text_color="#A1A1AA").pack(pady=40)
            return

        dist = self.analysis["distribution"]

        # --- Pie chart ---
        self._add_chart("Expression Distribution (Pie)", lambda fig: self._pie(fig, dist))
        # --- Bar chart ---
        self._add_chart("Predictions per Expression (Bar)", lambda fig: self._bar(fig, dist))
        # --- Timeline ---
        self._add_chart("Predictions Over Time (Timeline)",
                        lambda fig: self._timeline(fig, self.preds))
        # --- Confidence line ---
        self._add_chart("Prediction Confidence Over Frames",
                        lambda fig: self._confidence(fig, self.preds))

    def _add_chart(self, title, draw_fn):
        card = ctk.CTkFrame(self.chart_container, fg_color="#1E222B", corner_radius=14)
        card.pack(fill="x", padx=10, pady=8)
        ctk.CTkLabel(card, text=title,
                     font=ctk.CTkFont(size=15, weight="bold"),
                     text_color="#F5F5F5").pack(anchor="w", padx=16, pady=(12, 4))

        fig = Figure(figsize=(10, 3.6), dpi=100, facecolor=THEME)
        draw_fn(fig)
        canvas = FigureCanvasTkAgg(fig, master=card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(0, 12))

    @staticmethod
    def _style_ax(ax, title=None):
        ax.set_facecolor(THEME)
        ax.tick_params(colors=TEXT)
        for spine in ax.spines.values():
            spine.set_color("#3A4050")
        if title:
            ax.set_title(title, color=TEXT)

    def _pie(self, fig, dist):
        if not dist:
            return
        ax = fig.add_subplot(111)
        labels = list(dist.keys())
        vals = list(dist.values())
        ax.pie(vals, labels=labels, autopct="%1.1f%%",
               colors=COLORS[:len(labels)],
               textprops={"color": TEXT})
        self._style_ax(ax)

    def _bar(self, fig, dist):
        ax = fig.add_subplot(111)
        labels = list(dist.keys())
        vals = list(dist.values())
        bars = ax.bar(labels, vals, color=COLORS[:len(labels)])
        self._style_ax(ax, "Count per Expression")
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v, str(v),
                    ha="center", va="bottom", color=TEXT, fontsize=9)

    def _timeline(self, fig, preds):
        ax = fig.add_subplot(111)
        by_expr = {}
        for p in preds:
            by_expr.setdefault(p["expression"], []).append(p["timestamp"])
        for i, (expr, ts) in enumerate(by_expr.items()):
            ax.scatter(ts, [i] * len(ts), s=18, alpha=0.7,
                       color=COLORS[i % len(COLORS)], label=expr)
        ax.set_yticks(range(len(by_expr)))
        ax.set_yticklabels(list(by_expr.keys()))
        ax.set_xlabel("Time (s)", color=TEXT)
        self._style_ax(ax, "Expression Timeline")

    def _confidence(self, fig, preds):
        ax = fig.add_subplot(111)
        xs = [p["frame_number"] for p in preds]
        ys = [p["confidence"] for p in preds]
        ax.plot(xs, ys, color="#6366F1", linewidth=1.5)
        ax.fill_between(xs, ys, color="#6366F1", alpha=0.2)
        ax.set_ylim(0, 1)
        ax.set_xlabel("Frame", color=TEXT)
        ax.set_ylabel("Confidence", color=TEXT)
        self._style_ax(ax, "Confidence over Frames")