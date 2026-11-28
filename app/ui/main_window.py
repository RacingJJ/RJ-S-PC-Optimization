from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk

from app.core.cleanup import find_cleanup_candidates
from app.core.storage import format_bytes, scan_largest_files
from app.core.system_info import get_system_metrics
from app.core.optimization_catalog import get_optimizations
from app.core.registry_tweaks import apply_tweak, is_applied, undo_tweak


BG = "#101114"
SIDEBAR = "#181A1F"
PANEL = "#20232A"
CARD = "#272B33"
BORDER = "#343943"
TEXT = "#F4F5F7"
MUTED = "#A0A6B1"
RED = "#E34B4B"
RED_HOVER = "#C83B3B"
GREEN = "#4CC38A"


class RJPCOptimizerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("RJ PC Optimizer 0.2.0")
        self.geometry("1180x780")
        self.minsize(980, 660)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        self.configure(fg_color=BG)
        self._scan_lock = threading.Lock()
        self._closing = False
        self._metrics_after = None
        self._build_layout()
        self._refresh_metrics()
        self.protocol("WM_DELETE_WINDOW", self._close)

    def _card(self, parent, title: str, subtitle: str | None = None):
        frame = ctk.CTkFrame(parent, fg_color=PANEL, corner_radius=16, border_width=1, border_color=BORDER)
        ctk.CTkLabel(frame, text=title, text_color=TEXT, font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=18, pady=(16, 2))
        if subtitle:
            ctk.CTkLabel(frame, text=subtitle, text_color=MUTED, font=ctk.CTkFont(size=11)).pack(anchor="w", padx=18, pady=(0, 12))
        return frame

    def _build_layout(self):
        shell = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        shell.pack(fill="both", expand=True)
        sidebar = ctk.CTkFrame(shell, width=220, fg_color=SIDEBAR, corner_radius=0)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=20, pady=(25, 30))
        ctk.CTkLabel(brand, text="RJ", width=42, height=42, corner_radius=12, fg_color=RED, text_color="white", font=ctk.CTkFont(size=20, weight="bold")).pack(side="left")
        brand_text = ctk.CTkFrame(brand, fg_color="transparent")
        brand_text.pack(side="left", padx=10)
        ctk.CTkLabel(brand_text, text="RJ PC", text_color=TEXT, font=ctk.CTkFont(size=17, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(brand_text, text="OPTIMIZER", text_color=MUTED, font=ctk.CTkFont(size=9, weight="bold")).pack(anchor="w")

        self.nav_buttons = {}
        for label in ("Overview", "Storage", "Cleanup", "Optimizations", "Settings"):
            button = ctk.CTkButton(sidebar, text=label, anchor="w", height=42, corner_radius=10,
                fg_color=RED if label == "Overview" else "transparent",
                hover_color=RED_HOVER if label == "Overview" else CARD,
                text_color=TEXT, command=lambda page=label: self._show_page(page))
            button.pack(fill="x", padx=14, pady=3)
            self.nav_buttons[label] = button
        ctk.CTkLabel(sidebar, text="BETA · WINDOWS TOOLKIT", text_color="#777F8C", font=ctk.CTkFont(size=9, weight="bold")).pack(side="bottom", anchor="w", padx=20, pady=18)

        self.content = ctk.CTkFrame(shell, fg_color=BG, corner_radius=0)
        self.content.pack(side="left", fill="both", expand=True, padx=28, pady=24)
        self._show_page("Overview")

    def _clear_content(self):
        for child in self.content.winfo_children():
            child.destroy()

    def _heading(self, title: str, subtitle: str):
        ctk.CTkLabel(self.content, text=title, text_color=TEXT, font=ctk.CTkFont(size=27, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(self.content, text=subtitle, text_color=MUTED, font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(3, 20))

    def _show_page(self, page: str):
        self.current_page = page
        if page != "Overview" and self._metrics_after is not None:
            try:
                self.after_cancel(self._metrics_after)
            except tk.TclError:
                pass
            self._metrics_after = None
        for name, button in self.nav_buttons.items():
            active = name == page
            button.configure(fg_color=RED if active else "transparent", hover_color=RED_HOVER if active else CARD)
        self._clear_content()
        if page == "Overview":
            self._page_overview()
        elif page == "Storage":
            self._page_storage()
        elif page == "Cleanup":
            self._page_cleanup()
        elif page == "Optimizations":
            self._page_optimizations()
        else:
            self._page_settings()

    def _page_overview(self):
        self._heading("System overview", "A clear picture of your PC. Monitoring runs separately from the interface.")
        metrics = ctk.CTkFrame(self.content, fg_color="transparent")
        metrics.pack(fill="x")
        self.metric_values = {}
        for key, title in (("cpu", "CPU usage"), ("memory", "Memory usage"), ("storage", "Drive space")):
            card = ctk.CTkFrame(metrics, fg_color=PANEL, corner_radius=16, border_width=1, border_color=BORDER)
            card.pack(side="left", fill="both", expand=True, padx=(0, 12))
            ctk.CTkLabel(card, text=title, text_color=MUTED, font=ctk.CTkFont(size=12)).pack(anchor="w", padx=18, pady=(16, 5))
            value = ctk.CTkLabel(card, text="--", text_color=TEXT, font=ctk.CTkFont(size=28, weight="bold"))
            value.pack(anchor="w", padx=18)
            bar = ctk.CTkProgressBar(card, progress_color=RED, height=8)
            bar.set(0)
            bar.pack(fill="x", padx=18, pady=(12, 18))
            self.metric_values[key] = (value, bar)
        info = self._card(self.content, "PC information", "Detected hardware and operating system")
        info.pack(fill="x", pady=(18, 0))
        self.system_info_label = ctk.CTkLabel(info, text="Loading system information…", text_color=MUTED, justify="left")
        self.system_info_label.pack(anchor="w", padx=18, pady=(4, 16))
        self.drive_summary = self._card(self.content, "Mounted drives", "Used and available space")
        self.drive_summary.pack(fill="x", pady=(18, 0))
        self.drive_list = ctk.CTkFrame(self.drive_summary, fg_color="transparent")
        self.drive_list.pack(fill="x", padx=18, pady=(0, 14))
        self._refresh_metrics()

    def _refresh_metrics(self):
        if self._closing:
            return
        if self._metrics_after is not None:
            try:
                self.after_cancel(self._metrics_after)
            except tk.TclError:
                pass
            self._metrics_after = None
        try:
            metrics = get_system_metrics()
            if hasattr(self, "metric_values"):
                cpu = metrics.cpu_percent / 100
                ram = metrics.memory_percent / 100
                disk_percent = max((float(d["percent"]) for d in metrics.drives), default=0) / 100
                for key, value, ratio in (("cpu", f"{metrics.cpu_percent:.0f}%", cpu), ("memory", f"{metrics.memory_percent:.0f}% · {metrics.memory_used_gb:.1f}/{metrics.memory_total_gb:.1f} GB", ram), ("storage", f"{len(metrics.drives)} drives", disk_percent)):
                    label, bar = self.metric_values[key]
                    label.configure(text=value)
                    bar.set(max(0, min(1, ratio)))
            if hasattr(self, "system_info_label"):
                self.system_info_label.configure(text=f"{metrics.platform_name}\n{metrics.processor}")
            if hasattr(self, "drive_list"):
                for child in self.drive_list.winfo_children():
                    child.destroy()
                for drive in metrics.drives:
                    line = ctk.CTkFrame(self.drive_list, fg_color="transparent")
                    line.pack(fill="x", pady=5)
                    ctk.CTkLabel(line, text=f"{drive['mount']}  ·  {drive['free_gb']} GB free of {drive['total_gb']} GB", text_color=TEXT).pack(side="left")
                    ctk.CTkLabel(line, text=f"{drive['percent']:.0f}% used", text_color=MUTED).pack(side="right")
            self._metrics_error = None
        except Exception as error:
            self._metrics_error = str(error)
        self._metrics_after = self.after(2500, self._refresh_metrics)

    def _page_storage(self):
        self._heading("Storage analyzer", "Find large files in your user folder without changing or deleting anything.")
        controls = self._card(self.content, "Largest files", "The first scan can take a while on large drives; the window remains responsive.")
        controls.pack(fill="x")
        row = ctk.CTkFrame(controls, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=(0, 12))
        self.storage_status = ctk.CTkLabel(row, text="Ready to scan your user folder", text_color=MUTED)
        self.storage_status.pack(side="left")
        self.storage_button = ctk.CTkButton(row, text="Scan user folder", fg_color=RED, hover_color=RED_HOVER, command=self._start_storage_scan)
        self.storage_button.pack(side="right")
        self.storage_results = ctk.CTkTextbox(self.content, height=360, fg_color=PANEL, text_color=TEXT, border_color=BORDER, border_width=1, corner_radius=14)
        self.storage_results.pack(fill="both", expand=True, pady=(14, 0))
        self.storage_results.insert("end", "No scan has been run yet.\n\nThis scan skips common Windows system folders and only reports file sizes.")
        self.storage_results.configure(state="disabled")

    def _start_storage_scan(self):
        if not self._scan_lock.acquire(blocking=False):
            return
        self.storage_button.configure(state="disabled", text="Scanning…")
        self.storage_status.configure(text="Scanning in the background…")
        def worker():
            try:
                results = scan_largest_files(__import__("pathlib").Path.home(), limit=100)
                error = None
            except Exception as exc:
                results, error = [], str(exc)
            try:
                self.after(0, lambda: self._finish_storage_scan(results, error))
            except tk.TclError:
                pass
        threading.Thread(target=worker, daemon=True, name="RJStorageScan").start()

    def _finish_storage_scan(self, results, error):
        self._scan_lock.release()
        if self._closing or self.current_page != "Storage" or not hasattr(self, "storage_results"):
            return
        self.storage_button.configure(state="normal", text="Scan again")
        self.storage_results.configure(state="normal")
        self.storage_results.delete("1.0", "end")
        if error:
            self.storage_status.configure(text="Scan failed")
            self.storage_results.insert("end", error)
        else:
            total = sum(int(item["size"]) for item in results)
            self.storage_status.configure(text=f"Showing {len(results)} largest files · {format_bytes(total)} combined")
            for item in results:
                self.storage_results.insert("end", f"{format_bytes(int(item['size'])):>10}   {item['path']}\n")
            if not results:
                self.storage_results.insert("end", "No files found in the selected scan scope.")
        self.storage_results.configure(state="disabled")

    def _page_cleanup(self):
        self._heading("Junk cleaner", "Stage 1 is preview-only. Nothing is deleted by this version.")
        card = self._card(self.content, "Temporary files", "Find user temporary files older than 7 days. Review results before any future cleanup action.")
        card.pack(fill="x")
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=(0, 14))
        self.cleanup_status = ctk.CTkLabel(row, text="Ready to inspect temporary files", text_color=MUTED)
        self.cleanup_status.pack(side="left")
        ctk.CTkButton(row, text="Preview cleanup", fg_color=RED, hover_color=RED_HOVER, command=self._start_cleanup_scan).pack(side="right")
        self.cleanup_results = ctk.CTkTextbox(self.content, height=360, fg_color=PANEL, text_color=TEXT, border_color=BORDER, border_width=1, corner_radius=14)
        self.cleanup_results.pack(fill="both", expand=True, pady=(14, 0))
        self.cleanup_results.insert("end", "Select Preview cleanup to calculate reclaimable temporary-file space.\nPersonal documents, downloads, photos, and game files are not cleanup targets.")
        self.cleanup_results.configure(state="disabled")

    def _start_cleanup_scan(self):
        self.cleanup_status.configure(text="Checking temporary files in the background…")
        def worker():
            try:
                result = find_cleanup_candidates(min_age_days=7)
                error = None
            except Exception as exc:
                result, error = None, str(exc)
            try:
                self.after(0, lambda: self._finish_cleanup_scan(result, error))
            except tk.TclError:
                pass
        threading.Thread(target=worker, daemon=True, name="RJCleanupPreview").start()

    def _finish_cleanup_scan(self, result, error):
        if self._closing or self.current_page != "Cleanup" or not hasattr(self, "cleanup_results"):
            return
        self.cleanup_results.configure(state="normal")
        self.cleanup_results.delete("1.0", "end")
        if error:
            self.cleanup_status.configure(text="Preview failed")
            self.cleanup_results.insert("end", error)
        else:
            self.cleanup_status.configure(text=f"Potential space: {format_bytes(int(result['total_bytes']))} · {len(result['files'])} files · {result['skipped']} inaccessible")
            self.cleanup_results.insert("end", f"Scan location: {result['root']}\n\n")
            for item in result["files"][:200]:
                self.cleanup_results.insert("end", f"{format_bytes(int(item['size'])):>10}   {item['path']}\n")
            if not result["files"]:
                self.cleanup_results.insert("end", "No eligible temporary files older than 7 days were found.")
        self.cleanup_results.configure(state="disabled")

    def _page_optimizations(self):
        self._heading("Optimization library", "Individual Windows settings with clear risk labels and one-click rollback.")
        notice = self._card(self.content, "Before you switch anything", "Changes affect your Windows user profile. Close open apps before changing settings, and restart Explorer or Windows if a change does not appear immediately.")
        notice.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(notice, text="Safe switches are low-risk preferences. Advanced switches can affect app behavior or startup time. Every switch is separate; nothing is bulk-applied.", text_color=MUTED, justify="left", wraplength=850).pack(anchor="w", padx=18, pady=(0, 16))

        listing = ctk.CTkScrollableFrame(self.content, fg_color="transparent", corner_radius=12)
        listing.pack(fill="both", expand=True)
        self.optimization_switches = {}

        groups = [
            ("safe", "SAFE SWITCHES", "Low-risk, per-user preferences and recording options.", GREEN),
            ("advanced", "ADVANCED · USE CAUTION", "Not safe for every setup. Read the trade-offs carefully before enabling.", RED),
        ]
        for category, heading, description, accent in groups:
            header = ctk.CTkFrame(listing, fg_color="transparent")
            header.pack(fill="x", pady=(12, 5))
            ctk.CTkLabel(header, text=heading, text_color=accent, font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w")
            ctk.CTkLabel(header, text=description, text_color=MUTED, font=ctk.CTkFont(size=11)).pack(anchor="w", pady=(2, 5))
            for tweak in get_optimizations(category):
                row = ctk.CTkFrame(listing, fg_color=PANEL, corner_radius=13, border_width=1, border_color=BORDER)
                row.pack(fill="x", pady=5)
                text_area = ctk.CTkFrame(row, fg_color="transparent")
                text_area.pack(side="left", fill="both", expand=True, padx=15, pady=12)
                ctk.CTkLabel(text_area, text=str(tweak["title"]), text_color=TEXT, font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w")
                ctk.CTkLabel(text_area, text=str(tweak["description"]), text_color=MUTED, font=ctk.CTkFont(size=10), justify="left", wraplength=760).pack(anchor="w", pady=(4, 4))
                ctk.CTkLabel(text_area, text=f"Impact: {tweak['impact']}", text_color=accent, font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w")
                variable = tk.BooleanVar(value=is_applied(tweak))
                switch = ctk.CTkSwitch(row, text="", variable=variable, progress_color=RED, command=lambda item=tweak, state=variable: self._on_optimization_toggle(item, state))
                switch.pack(side="right", padx=18)
                self.optimization_switches[str(tweak["id"])] = variable

        self.optimization_status = ctk.CTkLabel(self.content, text="Switches are applied individually. Original values are saved for undo.", text_color=MUTED, font=ctk.CTkFont(size=11))
        self.optimization_status.pack(anchor="w", pady=(10, 0))

    def _on_optimization_toggle(self, tweak: dict[str, object], variable: tk.BooleanVar):
        enabled = bool(variable.get())
        title = str(tweak["title"])
        if enabled and tweak["category"] == "advanced":
            accepted = messagebox.askyesno(
                "Advanced setting warning",
                f"{title}\\n\\n{tweak['description']}\\n\\nThis may affect Windows behavior. Continue?\\n\\nYou can switch it off later to restore the saved original values.",
                icon="warning", parent=self,
            )
            if not accepted:
                variable.set(False)
                return
        if not enabled:
            accepted = messagebox.askyesno(
                "Restore original setting?",
                f"Undo {title} and restore the value saved before RJ PC Optimizer changed it?",
                parent=self,
            )
            if not accepted:
                variable.set(True)
                return
        try:
            if enabled:
                apply_tweak(tweak)
                status = f"Applied: {title}"
            else:
                undo_tweak(tweak)
                status = f"Restored original setting: {title}"
            if hasattr(self, "optimization_status"):
                self.optimization_status.configure(text=status, text_color=GREEN)
        except Exception as error:
            variable.set(not enabled)
            messagebox.showerror("Could not change setting", f"{title}\\n\\n{error}", parent=self)
            if hasattr(self, "optimization_status"):
                self.optimization_status.configure(text=f"Could not change {title}. No success was reported.", text_color=RED)

    def _page_settings(self):
        self._heading("Settings", "Application preferences")
        card = self._card(self.content, "RJ PC Optimizer", "Version 0.2.0 · Development build")
        card.pack(fill="x")
        ctk.CTkLabel(card, text="Red accent · Dark interface · Background scans\n\nSystem monitoring is read-only. Cleanup currently displays a preview and does not delete files.", text_color=MUTED, justify="left").pack(anchor="w", padx=18, pady=(0, 18))

    def _close(self):
        self._closing = True
        if self._metrics_after is not None:
            try:
                self.after_cancel(self._metrics_after)
            except tk.TclError:
                pass
            self._metrics_after = None
        self.destroy()
