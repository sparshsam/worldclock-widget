"""
World Clock Widget — Multi-timezone desktop clock for Windows.

A frameless, always-on-top widget that shows multiple timezone clocks
simultaneously. Features drag-to-move, dark/light themes, click-through
mode, and config persistence.

Requires Python 3.9+ and tkinter (bundled with Python on Windows).
"""

from .app import WorldClockWidget, _friendly_name

__version__ = "0.1.0"
__all__ = ["WorldClockWidget", "_friendly_name", "main"]


def main():
    """Launch the world clock widget."""
    app = WorldClockWidget()
    app.run()


if __name__ == "__main__":
    main()
