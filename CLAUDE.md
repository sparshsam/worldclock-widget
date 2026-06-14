# Claude Code Instructions

## Project Overview

World Clock Widget — a lightweight local desktop world clock for Windows (Python/tkinter, v0.1.0 prototype).

## Commands

```bash
python clock_widget.pyw       # Run the widget (double-click on Windows)
python -m worldclock_widget   # Run from package
pip install -e .              # Editable install
ruff check src/               # Lint (with ".[dev]" extra)
python -m compileall src/     # Syntax check
```

## Product Boundaries

- Local-only desktop utility — no network features
- Windows-only (uses Win32 ctypes API)
- Prototype maturity — no automated tests yet
- See AGENTS.md for full product boundaries
