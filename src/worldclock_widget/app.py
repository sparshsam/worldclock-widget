#!/usr/bin/env python3
"""
World Clock Widget — Multi-timezone desktop clock for Windows.

Shows several timezone clocks in a frameless, always-on-top widget.
Features: drag-to-move, right-click menu, dark/light themes, click-through mode,
timezone add/remove, config persistence.

Requires: Python 3.9+ (uses zoneinfo from stdlib), tkinter (usually bundled).
"""

import json
import os
import subprocess
import sys as _sys
import tkinter as tk

# Auto-install tzdata on Windows (missing from std Python install)
try:
    from zoneinfo import ZoneInfo, available_timezones
except ModuleNotFoundError:
    subprocess.check_call([_sys.executable, "-m", "pip", "install", "tzdata", "--quiet"])
    from zoneinfo import ZoneInfo, available_timezones
from datetime import datetime
import ctypes

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Config file lives alongside the script or in %APPDATA% as fallback.
_script_dir = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(_script_dir, "clock_config.json")
ALT_CONFIG = os.path.join(
    os.environ.get("APPDATA", os.path.expanduser("~")),
    "WorldClockWidget",
    "clock_config.json",
)

if not os.access(_script_dir, os.W_OK):
    CONFIG_FILE = ALT_CONFIG

DEFAULT_TIMEZONES = [
    "Asia/Kolkata",  # Mumbai
]

# Windows extended-style constants for click-through.
GWL_EXSTYLE = -20
WS_EX_TRANSPARENT = 0x00000020
WS_EX_LAYERED = 0x00080000

# Virtual-key codes used for hotkey polling.
VK_CONTROL = 0x11
VK_MENU = 0x12  # Alt
VK_T = 0x54


# ---------------------------------------------------------------------------
# Theme definitions
# ---------------------------------------------------------------------------

THEMES = {
    "dark": {
        "bg": "#1a1a2e",
        "title_bg": "#16213e",
        "title_fg": "#e0e0e0",
        "clock_bg": "#0f3460",
        "city_fg": "#e94560",
        "time_fg": "#ffffff",
        "ampm_fg": "#a0a0a0",
        "border": "#0f3460",
        "menu_bg": "#16213e",
        "menu_fg": "#e0e0e0",
        "menu_select": "#0f3460",
        "hit_highlight_bg": "#1a1a3e",
    },
    "light": {
        "bg": "#f0f4f8",
        "title_bg": "#2c3e50",
        "title_fg": "#ecf0f1",
        "clock_bg": "#ffffff",
        "city_fg": "#c0392b",
        "time_fg": "#2c3e50",
        "ampm_fg": "#7f8c8d",
        "border": "#bdc3c7",
        "menu_bg": "#ffffff",
        "menu_fg": "#2c3e50",
        "menu_select": "#3498db",
        "hit_highlight_bg": "#e8f4fd",
    },
}

# ---------------------------------------------------------------------------
# Timezone picker dialog
# ---------------------------------------------------------------------------


class TimezonePicker(tk.Toplevel):
    """Searchable dialog to pick a timezone from the IANA database."""

    def __init__(self, parent):
        super().__init__(parent)
        self.title("Add Timezone")
        self.geometry("420x520")
        self.minsize(300, 300)
        self.transient(parent)
        self.grab_set()
        self.attributes("-topmost", True)

        self.result = None
        self._all = sorted(available_timezones())
        self._filtered = list(self._all)

        # --- Search entry ---
        tk.Label(
            self,
            text="Search timezone (e.g. America/New_York):",
            font=("Segoe UI", 9),
            anchor="w",
        ).pack(fill=tk.X, padx=10, pady=(10, 2))

        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", self._on_search)
        entry = tk.Entry(
            self, textvariable=self._search_var, font=("Consolas", 10)
        )
        entry.pack(fill=tk.X, padx=10, pady=(0, 5))
        entry.focus_set()

        # --- Listbox + scrollbar ---
        frame = tk.Frame(self)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        sb = tk.Scrollbar(frame, orient=tk.VERTICAL)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        self._lb = tk.Listbox(
            frame,
            yscrollcommand=sb.set,
            font=("Consolas", 9),
            activestyle="dotbox",
            exportselection=False,
        )
        self._lb.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.config(command=self._lb.yview)

        self._populate()

        # --- Bindings ---
        self._lb.bind("<Double-Button-1>", self._select)
        entry.bind("<Return>", self._select)
        entry.bind("<Escape>", lambda e: self.destroy())

        # --- Buttons ---
        btn_row = tk.Frame(self)
        btn_row.pack(fill=tk.X, padx=10, pady=(0, 10))
        tk.Button(btn_row, text="Add", width=10, command=self._select).pack(
            side=tk.RIGHT, padx=2
        )
        tk.Button(
            btn_row, text="Cancel", width=10, command=self.destroy
        ).pack(side=tk.RIGHT, padx=2)

        self.wait_window()

    # ---- internal helpers -------------------------------------------------

    def _populate(self):
        self._lb.delete(0, tk.END)
        for tz in self._filtered:
            self._lb.insert(tk.END, tz)

    def _on_search(self, *_):
        q = self._search_var.get().lower()
        self._filtered = (
            [t for t in self._all if q in t.lower()] if q else list(self._all)
        )
        self._populate()
        if self._filtered:
            self._lb.see(0)
            self._lb.selection_set(0)

    def _select(self, *_):
        sel = self._lb.curselection()
        if sel:
            self.result = self._filtered[sel[0]]
        self.destroy()


# ---------------------------------------------------------------------------
# Main widget application
# ---------------------------------------------------------------------------


class WorldClockWidget:
    """Frameless, always-on-top multi-timezone clock.

    Usage:
        app = WorldClockWidget()
        app.run()
    """

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("World Clock")

        # Load saved config (merged with defaults for new keys).
        self.config = self._load_config()

        # --- Theme ---------------------------------------------------------
        self.dark_theme = self.config.get("dark_theme", True)
        self.click_through = self.config.get("click_through", False)
        self.use_24h = self.config.get("use_24h", False)
        self.colors = self._resolve_colors()

        # --- Window style --------------------------------------------------
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.92)

        # Perform initial sizing / positioning without flicker.
        self.root.update_idletasks()

        # --- Top-level frame -----------------------------------------------
        self.frame = tk.Frame(self.root, bg=self.colors["bg"])
        self.frame.pack(fill=tk.BOTH, expand=True)

        # --- Title bar (draggable) -----------------------------------------
        self._build_title_bar()

        # --- Clock container -----------------------------------------------
        self._clock_container = tk.Frame(self.frame, bg=self.colors["bg"])
        self._clock_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 8))

        self._clock_frames = []  # list of dicts with widget refs + tz name
        self._rebuild_clocks()

        # --- Context menu --------------------------------------------------
        self._build_menu()

        # --- Geometry ------------------------------------------------------
        pos = self.config.get("position", {"x": 100, "y": 100})
        self.root.geometry(f"+{pos['x']}+{pos['y']}")

        # Fire window-show cleanup after layout settles.
        self.root.after_idle(self._max_width_min_height_grip)
        self.root.after(50, self._max_width_min_height_grip)

        # --- Click-through state -------------------------------------------
        if self.click_through:
            self._apply_click_through(True)

        # --- Hotkey polling for click-through recovery ---------------------
        self._hotkey_pressed = False
        self._check_hotkey()

        # --- Start clock tick loop -----------------------------------------
        self._tick()

        # Clean shutdown.
        self.root.protocol("WM_DELETE_WINDOW", self.quit)

    # ======================================================================
    #  Build helpers
    # ======================================================================

    def _build_title_bar(self):
        """Create the draggable title bar with a close button."""
        bar = tk.Frame(self.frame, bg=self.colors["title_bg"], height=26)
        bar.pack(fill=tk.X, side=tk.TOP)
        bar.pack_propagate(False)

        lbl = tk.Label(
            bar,
            text="\U0001f30d  World Clocks",
            bg=self.colors["title_bg"],
            fg=self.colors["title_fg"],
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        )
        lbl.pack(side=tk.LEFT, padx=8)

        # Close button (looks like a label, acts like a button).
        close = tk.Label(
            bar,
            text="\u2715",
            bg=self.colors["title_bg"],
            fg=self.colors["title_fg"],
            font=("Segoe UI", 10),
            cursor="hand2",
            width=3,
        )
        close.pack(side=tk.RIGHT)
        close.bind("<Button-1>", lambda e: self.quit())

        # Hover highlight for close button.
        def _cb_enter(e):
            close.config(bg=self.colors["menu_select"])

        def _cb_leave(e):
            close.config(bg=self.colors["title_bg"])

        close.bind("<Enter>", _cb_enter)
        close.bind("<Leave>", _cb_leave)

        # Make the entire title bar draggable.
        for w in (bar, lbl):
            w.bind("<Button-1>", self._drag_start)
            w.bind("<B1-Motion>", self._drag_move)

        # A thin grip line at the bottom of the title bar for visual polish.
        grip = tk.Frame(self.frame, bg=self.colors["border"], height=1)
        grip.pack(fill=tk.X, side=tk.TOP)

        self._title_bar = bar
        self._grip = grip

    def _build_menu(self):
        """Create the right-click context menu (rebuilt on theme toggle)."""
        try:
            self.menu.destroy()
        except AttributeError:
            pass

        menu_bg = self.colors["menu_bg"]
        menu_fg = self.colors["menu_fg"]
        menu_sel = self.colors["menu_select"]

        self.menu = tk.Menu(
            self.root,
            tearoff=0,
            bg=menu_bg,
            fg=menu_fg,
            activebackground=menu_sel,
            activeforeground="white",
            font=("Segoe UI", 9),
        )

        # ---- Add Timezone submenu ----
        add_menu = tk.Menu(
            self.menu, tearoff=0, bg=menu_bg, fg=menu_fg,
            activebackground=menu_sel, activeforeground="white",
        )
        popular = [
            "Asia/Kolkata",  # Mumbai
            "America/New_York",
            "Europe/London",
            "Asia/Tokyo",
            "America/Los_Angeles",
            "Europe/Paris",
            "Europe/Berlin",
            "Asia/Shanghai",
            "Asia/Dubai",
            "Australia/Sydney",
            "America/Chicago",
            "America/Denver",
            "America/Sao_Paulo",
            "Africa/Cairo",
            "Pacific/Auckland",
        ]
        for tz in popular:
            add_menu.add_command(
                label=f"{_friendly_name(tz)}  ({tz})",
                command=lambda t=tz: self._add_tz(t),
            )
        add_menu.add_separator()
        add_menu.add_command(
            label="Search all timezones\u2026", command=self._add_custom_tz
        )
        self.menu.add_cascade(label="Add Timezone", menu=add_menu)

        # ---- Remove Timezone submenu ----
        self._remove_menu = tk.Menu(
            self.menu, tearoff=0, bg=menu_bg, fg=menu_fg,
            activebackground=menu_sel, activeforeground="white",
        )
        self._refresh_remove_menu()
        self.menu.add_cascade(label="Remove Timezone", menu=self._remove_menu)

        self.menu.add_separator()

        # ---- 12 / 24 hour toggle ----
        fmt_label = "24-Hour Format" if not self.use_24h else "12-Hour Format"
        self.menu.add_command(label=fmt_label, command=self._toggle_format)

        # ---- Theme toggle ----
        theme_label = "\u2600\ufe0f  Light Mode" if self.dark_theme else "\U0001f319  Dark Mode"
        self.menu.add_command(label=theme_label, command=self._toggle_theme)

        # ---- Click-through ----
        ct = self.click_through
        ct_label = ("\u2705  Click-Through" if ct else "\u2b1c  Click-Through")
        self.menu.add_command(label=ct_label, command=self._toggle_click_through)

        self.menu.add_separator()
        self.menu.add_command(label="Quit", command=self.quit)

        # Bind right-click (button-3) anywhere in the window.
        self.root.bind("<Button-3>", self._show_menu)

    def _refresh_remove_menu(self):
        self._remove_menu.delete(0, tk.END)
        tzs = self.config.get("timezones", list(DEFAULT_TIMEZONES))
        for tz in tzs:
            self._remove_menu.add_command(
                label=f"Remove {_friendly_name(tz)}",
                command=lambda t=tz: self._remove_tz(t),
            )

    def _show_menu(self, event):
        self._refresh_remove_menu()
        self.menu.tk_popup(event.x_root, event.y_root)

    # ======================================================================
    #  Clock display logic
    # ======================================================================

    def _rebuild_clocks(self):
        """Destroy and recreate all clock display widgets."""
        # Destroy old container and rebuild from scratch to avoid layout glitches.
        old = self._clock_container
        old.pack_forget()
        old.destroy()

        self._clock_container = tk.Frame(self.frame, bg=self.colors["bg"])
        self._clock_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 8))

        self._clock_frames.clear()
        tzs = self.config.get("timezones", list(DEFAULT_TIMEZONES))
        for tz in tzs:
            cf = self._create_clock_widget(tz)
            self._clock_frames.append(cf)

    def _create_clock_widget(self, tz_name):
        """Return a Frame containing a single clock display."""
        friendly = _friendly_name(tz_name)

        outer = tk.Frame(
            self._clock_container,
            bg=self.colors["clock_bg"],
            highlightbackground=self.colors["border"],
            highlightthickness=1,
            highlightcolor=self.colors["border"],
        )
        outer.pack(fill=tk.X, pady=2)

        inner = tk.Frame(outer, bg=self.colors["clock_bg"])
        inner.pack(fill=tk.BOTH, expand=True, padx=10, pady=6)

        # --- City name ---
        city = tk.Label(
            inner,
            text=friendly,
            bg=self.colors["clock_bg"],
            fg=self.colors["city_fg"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        )
        city.pack(fill=tk.X)

        # --- Time row (HH:MM:SS + AM/PM) ---
        time_row = tk.Frame(inner, bg=self.colors["clock_bg"])
        time_row.pack(fill=tk.X)

        time_lbl = tk.Label(
            time_row,
            text="--:--:--",
            bg=self.colors["clock_bg"],
            fg=self.colors["time_fg"],
            font=("Consolas", 20, "bold"),
            anchor="w",
        )
        time_lbl.pack(side=tk.LEFT)

        ampm_lbl = tk.Label(
            time_row,
            text="",
            bg=self.colors["clock_bg"],
            fg=self.colors["ampm_fg"],
            font=("Segoe UI", 9),
            anchor="w",
        )
        ampm_lbl.pack(side=tk.LEFT, padx=(4, 0), pady=(6, 0))

        return {
            "tz": tz_name,
            "outer": outer,
            "city": city,
            "time": time_lbl,
            "ampm": ampm_lbl,
        }

    def _tick(self):
        """Update all clocks every second."""
        for cf in self._clock_frames:
            try:
                dt = datetime.now(ZoneInfo(cf["tz"]))
                if self.use_24h:
                    time_str = dt.strftime("%H:%M:%S")
                    ampm_str = dt.strftime("%z")
                else:
                    time_str = dt.strftime("%I:%M:%S")
                    ampm_str = dt.strftime("%p")
                cf["time"].config(text=time_str)
                cf["ampm"].config(text=ampm_str)
            except Exception:
                cf["time"].config(text="--:--:--")
                cf["ampm"].config(text="")

        self.root.after(1000, self._tick)

    # ======================================================================
    #  Drag support
    # ======================================================================

    def _drag_start(self, event):
        self._drag_x = event.x
        self._drag_y = event.y

    def _drag_move(self, event):
        x = self.root.winfo_pointerx() - self._drag_x
        y = self.root.winfo_pointery() - self._drag_y
        self.root.geometry(f"+{x}+{y}")

    # ======================================================================
    #  Window sizing — width determined by content, no hardcoded width
    # ======================================================================

    def _max_width_min_height_grip(self):
        """Let the window shrink-wrap to its contents, then enforce a min height."""
        self.root.update_idletasks()
        # The window auto-sizes via pack — we just need to make sure it's not
        # created at an odd width.  update_idletasks is sufficient.

    # ======================================================================
    #  Config persistence
    # ======================================================================

    def _load_config(self):
        default = {
            "timezones": DEFAULT_TIMEZONES[:],
            "dark_theme": True,
            "click_through": False,
            "use_24h": False,
            "position": {"x": 100, "y": 100},
        }
        for path in (CONFIG_FILE, ALT_CONFIG):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                # Merge with defaults so newly-added keys always exist.
                for k, v in default.items():
                    cfg.setdefault(k, v)
                return cfg
            except (FileNotFoundError, json.JSONDecodeError):
                continue
        return default

    def _save_config(self):
        """Persist the current config to disk."""
        try:
            geo = self.root.geometry()
            # geometry string is "WxH+X+Y"
            if "+" in geo:
                parts = geo.split("+")
                self.config["position"] = {
                    "x": int(parts[-2]),
                    "y": int(parts[-1]),
                }
        except (ValueError, IndexError):
            pass

        # Ensure directory exists for ALT_CONFIG path.
        os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=2)
        except OSError:
            # Fall back to ALT_CONFIG.
            try:
                os.makedirs(os.path.dirname(ALT_CONFIG), exist_ok=True)
                with open(ALT_CONFIG, "w", encoding="utf-8") as f:
                    json.dump(self.config, f, indent=2)
            except OSError:
                pass  # Give up — only affects next launch.

    # ======================================================================
    #  Theme helpers
    # ======================================================================

    def _resolve_colors(self):
        key = "dark" if self.dark_theme else "light"
        return dict(THEMES[key])

    def _apply_theme(self):
        """Re-colour every widget for the current theme without a full rebuild."""
        self.colors = self._resolve_colors()

        # Top-level.
        self.root.config(bg=self.colors["bg"])

        # Frame & containers.
        self.frame.config(bg=self.colors["bg"])
        self._clock_container.config(bg=self.colors["bg"])

        # Title bar.
        self._title_bar.config(bg=self.colors["title_bg"])
        for child in self._title_bar.winfo_children():
            if isinstance(child, tk.Label):
                child.config(bg=self.colors["title_bg"], fg=self.colors["title_fg"])

        # Grip.
        self._grip.config(bg=self.colors["border"])

        # Clock widgets.
        for cf in self._clock_frames:
            outer = cf["outer"]
            inner = outer.winfo_children()[0]
            outer.config(
                bg=self.colors["clock_bg"],
                highlightbackground=self.colors["border"],
            )
            inner.config(bg=self.colors["clock_bg"])
            cf["city"].config(bg=self.colors["clock_bg"], fg=self.colors["city_fg"])
            cf["time"].config(bg=self.colors["clock_bg"], fg=self.colors["time_fg"])
            cf["ampm"].config(bg=self.colors["clock_bg"], fg=self.colors["ampm_fg"])
            for child in inner.winfo_children():
                if isinstance(child, tk.Frame):
                    child.config(bg=self.colors["clock_bg"])

        # Menu — need to rebuild since tk.Menu colour changes are unreliable.
        self._build_menu()

    # ======================================================================
    #  Click-through (Windows only)
    # ======================================================================

    def _apply_click_through(self, enabled):
        """Set or clear WS_EX_TRANSPARENT so mouse clicks pass through."""
        try:
            hwnd = self.root.winfo_id()
            user32 = ctypes.windll.user32
            style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            if enabled:
                user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_TRANSPARENT)
            else:
                user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style & ~WS_EX_TRANSPARENT)
        except Exception:
            pass

    def _check_hotkey(self):
        """Poll Ctrl+Alt+T (physical key state) so user can escape click-through
        even when the widget has no focus."""
        try:
            user32 = ctypes.windll.user32
            ctrl = (user32.GetAsyncKeyState(VK_CONTROL) & 0x8000) != 0
            alt = (user32.GetAsyncKeyState(VK_MENU) & 0x8000) != 0
            t = (user32.GetAsyncKeyState(VK_T) & 0x8000) != 0

            if ctrl and alt and t and not self._hotkey_pressed:
                self._hotkey_pressed = True
                self.root.after_idle(self._toggle_click_through)
            elif not (ctrl and alt and t):
                self._hotkey_pressed = False
        except Exception:
            pass

        self.root.after(200, self._check_hotkey)

    # ======================================================================
    #  Actions (triggered by menu / hotkeys)
    # ======================================================================

    def _add_tz(self, tz):
        tzs = self.config.setdefault("timezones", [])
        if tz not in tzs:
            tzs.append(tz)
            self._save_config()
            self._rebuild_clocks()
            self._max_width_min_height_grip()

    def _add_custom_tz(self):
        picker = TimezonePicker(self.root)
        tz = picker.result
        if tz is not None:
            self._add_tz(tz)

    def _remove_tz(self, tz):
        tzs = self.config.get("timezones", [])
        if len(tzs) <= 1:
            # Don't allow removal of the last timezone — widget would be empty.
            return
        if tz in tzs:
            tzs.remove(tz)
            self._save_config()
            self._rebuild_clocks()
            self._max_width_min_height_grip()

    def _toggle_theme(self):
        self.dark_theme = not self.dark_theme
        self.config["dark_theme"] = self.dark_theme
        self._save_config()
        self._apply_theme()

    def _toggle_format(self):
        self.use_24h = not self.use_24h
        self.config["use_24h"] = self.use_24h
        self._save_config()

    def _toggle_click_through(self):
        self.click_through = not self.click_through
        self.config["click_through"] = self.click_through
        self._save_config()
        self._apply_click_through(self.click_through)
        self._build_menu()  # Refresh label

    # ======================================================================
    #  Lifecycle
    # ======================================================================

    def quit(self):
        self._save_config()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


# ===========================================================================
# Module-level helpers
# ===========================================================================


def _friendly_name(tz_name):
    """Convert 'America/New_York' -> 'New York'; 'Asia/Tokyo' -> 'Tokyo'."""
    parts = tz_name.replace("_", " ").split("/")
    return parts[-1] if len(parts) >= 2 else tz_name


# ===========================================================================
# Entry point
# ===========================================================================

if __name__ == "__main__":
    app = WorldClockWidget()
    app.run()
