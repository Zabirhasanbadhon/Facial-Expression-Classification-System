"""Settings page."""
import os
import json
import customtkinter as ctk
from tkinter import messagebox


SETTINGS_PATH = os.path.join(os.path.dirname(__file__), "..", "app_settings.json")


DEFAULT_SETTINGS = {
    "theme": "dark",
    "frame_interval": "Every 10th frame",
    "playback_speed": 1.0,
    "show_confidence": True,
    "export_dir": "",
}


class SettingsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="#111318")
        self.app = app
        self.settings = self._load()
        self._build()

    def _load(self):
        if os.path.isfile(SETTINGS_PATH):
            try:
                with open(SETTINGS_PATH) as f:
                    s = json.load(f)
                return {**DEFAULT_SETTINGS, **s}
            except Exception:
                pass
        return dict(DEFAULT_SETTINGS)

    def _save(self):
        try:
            with open(SETTINGS_PATH, "w") as f:
                json.dump(self.settings, f, indent=2)
            messagebox.showinfo("Saved", "Settings saved.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(28, 10))
        ctk.CTkLabel(header, text="Settings",
                     font=ctk.CTkFont(size=26, weight="bold"),
                     text_color="#F5F5F5").pack(side="left")

        card = ctk.CTkFrame(self, fg_color="#1E222B", corner_radius=14)
        card.pack(fill="x", padx=30, pady=10)
        ctk.CTkLabel(card, text="Preferences",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color="#F5F5F5").pack(anchor="w", padx=18, pady=(14, 6))

        # Frame interval
        self.interval_var = ctk.StringVar(value=self.settings["frame_interval"])
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=4)
        ctk.CTkLabel(row, text="Frame extraction interval:",
                     text_color="#A1A1AA").pack(side="left")
        ctk.CTkOptionMenu(row, values=["Every 5th frame", "Every 10th frame",
                                        "Every 15th frame", "Every 30th frame"],
                          variable=self.interval_var).pack(side="left", padx=10)

        # Show confidence
        self.conf_var = ctk.BooleanVar(value=self.settings["show_confidence"])
        row2 = ctk.CTkFrame(card, fg_color="transparent")
        row2.pack(fill="x", padx=18, pady=4)
        ctk.CTkLabel(row2, text="Show prediction confidence:",
                     text_color="#A1A1AA").pack(side="left")
        ctk.CTkSwitch(row2, variable=self.conf_var, text="").pack(side="left", padx=10)

        # Export dir
        row3 = ctk.CTkFrame(card, fg_color="transparent")
        row3.pack(fill="x", padx=18, pady=4)
        ctk.CTkLabel(row3, text="Default export directory:",
                     text_color="#A1A1AA").pack(side="left")
        self.export_entry = ctk.CTkEntry(row3, width=320)
        self.export_entry.insert(0, self.settings.get("export_dir", ""))
        self.export_entry.pack(side="left", padx=10)

        # Actions
        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.pack(fill="x", padx=18, pady=14)
        ctk.CTkButton(btns, text="Save Settings", fg_color="#22C55E",
                      hover_color="#16A34A", command=self._apply_save).pack(side="left", padx=4)
        ctk.CTkButton(btns, text="Reset to Defaults", fg_color="#F59E0B",
                      hover_color="#D97706", command=self._reset).pack(side="left", padx=4)

        # Model info card
        mcard = ctk.CTkFrame(self, fg_color="#1E222B", corner_radius=14)
        mcard.pack(fill="x", padx=30, pady=10)
        ctk.CTkLabel(mcard, text="Model Information",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color="#F5F5F5").pack(anchor="w", padx=18, pady=(14, 6))
        model_ok = self.app.model_utils.model_exists()
        metrics = "—"
        mpath = os.path.join(os.path.dirname(__file__), "..", "models", "metrics.json")
        if os.path.isfile(mpath):
            try:
                with open(mpath) as f:
                    m = json.load(f)
                metrics = f"acc={m['accuracy']:.3f} · f1={m['f1']:.3f}"
            except Exception:
                pass
        ctk.CTkLabel(mcard,
                     text=f"Model file: {self.app.model_utils.model_path}\n"
                          f"Status: {'Loaded' if model_ok else 'Missing — run train_model.py'}\n"
                          f"Metrics: {metrics}",
                     text_color="#A1A1AA", justify="left",
                     font=ctk.CTkFont(size=12)).pack(anchor="w", padx=18, pady=(0, 14))

        # DB info
        dcard = ctk.CTkFrame(self, fg_color="#1E222B", corner_radius=14)
        dcard.pack(fill="x", padx=30, pady=10)
        ctk.CTkLabel(dcard, text="Database & App Info",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color="#F5F5F5").pack(anchor="w", padx=18, pady=(14, 6))
        ctk.CTkLabel(dcard,
                     text=f"Database: {self.app.db.path}\n"
                          f"Facial Expression Classification System v1.0\n"
                          f"All analysis runs locally — no data is uploaded.",
                     text_color="#A1A1AA", justify="left",
                     font=ctk.CTkFont(size=12)).pack(anchor="w", padx=18, pady=(0, 14))

    def _apply_save(self):
        self.settings["frame_interval"] = self.interval_var.get()
        self.settings["show_confidence"] = bool(self.conf_var.get())
        self.settings["export_dir"] = self.export_entry.get().strip()
        self._save()

    def _reset(self):
        self.settings = dict(DEFAULT_SETTINGS)
        self.interval_var.set(self.settings["frame_interval"])
        self.conf_var.set(self.settings["show_confidence"])
        self.export_entry.delete(0, "end")
        self.export_entry.insert(0, self.settings["export_dir"])
        self._save()