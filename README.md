# World Clock Widget

> **v0.1.0 prototype** — A lightweight, local desktop world clock widget for Windows.

[![Python version](https://img.shields.io/badge/python-%3E%3D3.9-blue?logo=python&logoColor=white)](https://python.org)
[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-blue.svg)](LICENSE)
[![CI](https://img.shields.io/github/actions/workflow/status/sparshsam/worldclock-widget/ci.yml?branch=main&label=CI)](https://github.com/sparshsam/worldclock-widget/actions/workflows/ci.yml)
[![Platform](https://img.shields.io/badge/platform-windows-lightgrey)](https://github.com/sparshsam/worldclock-widget)
[![Status](https://img.shields.io/badge/status-prototype-yellow)](ROADMAP.md)

---

## Overview

A frameless, always-on-top desktop widget that displays multiple timezone clocks simultaneously. Built with Python and tkinter during an early app-building sprint.

The widget sits unobtrusively on your desktop — drag it anywhere, toggle dark/light themes, enable click-through mode for a pure overlay, and add or remove timezones from the full IANA database.

## Features

| Surface | Description |
|---------|-------------|
| **Multi-timezone clocks** | Add/remove any IANA timezone via right-click menu |
| **Always-on-top** | Stays above all other windows |
| **Drag-to-move** | Grab the title bar to reposition |
| **Semi-transparent** | Subtle 92 % opacity blends into the desktop |
| **Dark & light themes** | Toggle from the right-click menu |
| **12h / 24h format** | Switch with one click |
| **Click-through mode** | Mouse passes through the widget — ideal as an overlay |
| **Persistent config** | Timezone list, theme, position, and settings saved to `clock_config.json` |
| **Hotkey escape** | `Ctrl+Alt+T` toggles click-through mode globally |

## Screenshots

Screenshots will be added after the first packaged UI capture.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.9+ |
| GUI | tkinter (stdlib) |
| Timezone data | `zoneinfo` (stdlib) + `tzdata` (auto-installed on Windows) |
| Window management | `ctypes` / Win32 API |
| Packaging / Install | `pip`, double-click `.pyw`, or `install_startup.bat` |

## Getting Started

### Prerequisites

- **Python 3.9 or newer** installed on Windows
  - Download from [python.org](https://www.python.org/downloads/)
  - Ensure "Add Python to PATH" is checked during installation

### Run from source

```batch
python clock_widget.pyw
```

Or double-click `clock_widget.pyw` in File Explorer.

### Install as package

```bash
pip install -e .
python -m worldclock_widget
```

### First launch

The widget appears showing the default timezone (Asia/Kolkata). Right-click anywhere to:

- **Add Timezone** — pick from popular cities or search the full IANA database
- **Remove Timezone** — delete one from the current set
- **Toggle formats** — 12h ↔ 24h; dark ↔ light; click-through ↔ normal
- **Quit** — exits the widget

## Controls

| Action | How |
|--------|-----|
| **Move** | Drag the title bar |
| **Close** | Click the ✕ on the title bar |
| **Context menu** | Right-click anywhere on the widget |
| **Toggle click-through** | Right-click menu, or press `Ctrl+Alt+T` anywhere on your keyboard |
| **Quit** | Right-click → Quit, or `Alt+F4` (when widget has focus) |

## Repository Structure

```
worldclock-widget/
├── .github/workflows/ci.yml   — CI pipeline
├── assets/screenshots/         — UI screenshots (placeholder)
├── docs/
│   ├── README.md               — Documentation index
│   └── architecture.md         — System architecture
├── src/worldclock_widget/      — Application package
│   ├── __init__.py             — Package entry, version
│   ├── __main__.py             — `python -m` support
│   └── app.py                  — Main widget (tkinter, ~750 lines)
├── clock_widget.pyw            — Windows double-click launcher
├── install_startup.bat         — Windows Startup folder installer
├── pyproject.toml              — Python packaging metadata
├── .gitignore
├── .env.example
├── AGENTS.md                   — AI agent instructions
├── CHANGELOG.md                — Release history
├── CLAUDE.md                   — Claude Code instructions
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE                     — AGPL-3.0
├── README.md                   — This file
├── ROADMAP.md
├── SECURITY.md
└── SUPPORT.md
```

## Limitations

- **Windows only** — uses Win32 API (`ctypes.windll`) for click-through mode and hotkey polling
- **Prototype maturity** — single-file tkinter app, no automated tests, no packaging pipeline
- **No standalone executable** — requires Python to run (PyInstaller instructions provided for self-packaging)
- **Local only** — no sync, no network, no cloud

## Architecture Overview

The widget is a single-window tkinter application running a `mainloop` timer that updates time labels every second. Timezone data comes from Python's `zoneinfo` module (with `tzdata` as fallback on Windows). Configuration is persisted as JSON alongside the script or in `%APPDATA%`.

For details, see [docs/architecture.md](docs/architecture.md).

## Roadmap

See [ROADMAP.md](ROADMAP.md) for planned development.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for workflow and standards.

## License

This project is licensed under the GNU Affero General Public License v3.0 — see [LICENSE](LICENSE) for details.

---

*Last updated: 2026-06-14*

<br>

---

<br>

<p align="center">
  <strong>Part of the Kovina Collection</strong>
</p>

<p align="center">
  <a href="https://github.com/sparshsam/openreader">OpenReader</a> ·
  <a href="https://github.com/sparshsam/openjournal">OpenJournal</a> ·
  <a href="https://github.com/sparshsam/openledger">OpenLedger</a> ·
  <a href="https://github.com/sparshsam/opentone">OpenTone</a> ·
  <a href="https://github.com/sparshsam/openpalette">OpenPalette</a> ·
  <a href="https://github.com/sparshsam/openconvert">OpenConvert</a>
</p>

<p align="center">
  <a href="https://github.com/sparshsam/opensnap">OpenSnap</a> ·
  <a href="https://github.com/sparshsam/worldclock-widget">WorldClock Widget</a> ·
  <a href="https://github.com/sparshsam/openproof">OpenProof</a> ·
  <a href="https://github.com/sparshsam/opensend">OpenSend</a> ·
  <a href="https://github.com/sparshsam/opensprout">OpenSprout</a>
</p>

<p align="center">
  <a href="https://github.com/sparshsam/wordwise">WordWise</a> ·
  <a href="https://github.com/sparshsam/openscrabble">OpenScrabble</a> ·
  <a href="https://github.com/sparshsam/chess">Chess</a> ·
  <a href="https://github.com/sparshsam/hisstastic">Hisstastic</a>
</p>

<p align="center">
  <sub>Minimal, focused tools for everyday tasks.</sub>
</p>