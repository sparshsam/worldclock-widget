# Architecture

## Overview

World Clock Widget is a single-window tkinter desktop application for Windows. It displays multiple timezone clocks in a frameless, always-on-top widget with configurable appearance and behavior.

## Current Architecture

```
User Desktop
  └── WorldClockWidget (tkinter.Tk)
      ├── Title bar (tkinter.Frame)
      │   ├── Label ("🌍  World Clocks")
      │   └── Close button (✕)
      ├── Clock container (tkinter.Frame)
      │   ├── Clock frame 1 (tz: Asia/Kolkata)
      │   │   ├── City label
      │   │   ├── Time label (HH:MM:SS)
      │   │   └── AM/PM label
      │   ├── Clock frame 2 (tz: America/New_York)
      │   └── ...
      └── Context menu (tkinter.Menu)
          ├── Add timezone (popular list + search dialog)
          ├── Remove timezone
          ├── Format/theme/click-through toggles
          └── Quit
```

## Data Flow

```
User interaction → Event handlers
  ├── Right-click → Context menu → Actions (add/remove/toggle)
  ├── Drag → Title bar → Window geometry update
  └── Hotkey → GetAsyncKeyState poll → Toggle click-through

Timer loop (every 1000 ms)
  └── Tick → datetime.now(ZoneInfo) per timezone → Update labels

Config persistence
  └── JSON file (clock_config.json)
      ├── Script directory (preferred)
      └── %APPDATA%\WorldClockWidget (fallback)
```

## Key Components

### WorldClockWidget class
The main application class. Creates the tkinter root window, builds the UI, manages state, and runs the event loop.

### TimezonePicker class
A modal search dialog (`tk.Toplevel`) that displays the full IANA timezone list filtered by a search string. Returns the selected timezone to the caller.

### Theme system
Two themes (dark, light) defined as dictionaries of colour values. Theme changes are applied in-place by reconfiguring widget colours without a full UI rebuild.

### Click-through mode
Uses the Windows Win32 API (`SetWindowLongW` / `GetWindowLongW`) to set or clear the `WS_EX_TRANSPARENT` extended window style. A polling loop (`_check_hotkey`) monitors physical key state for `Ctrl+Alt+T` to toggle click-through even when the widget lacks focus.

## Platform Assumptions

- **Windows only** — relies on `ctypes.windll` for Win32 API access
- **Python 3.9+** — uses `zoneinfo` from stdlib (added in Python 3.9)
- **tkinter** — bundled with Python on Windows
- **tzdata** — optional pip package; auto-installed if `zoneinfo` cannot find the IANA database

## File Layout

```
src/worldclock_widget/
├── __init__.py    # Package entry, version constant, re-exports
├── __main__.py    # "python -m worldclock_widget" entry
└── app.py         # WorldClockWidget (~750 lines, tkinter application)
```

## Limitations

- Frameless window cannot be resized by the user
- No standalone executable (requires Python + tkinter)
- Single-instance only
- No monitor-edge snapping
