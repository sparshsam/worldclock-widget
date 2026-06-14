# AI Agent Instructions

## Project Identity

World Clock Widget is a lightweight local desktop utility — a frameless, always-on-top multi-timezone clock for Windows. It is a prototype (v0.1.0) built with Python and tkinter.

## Product Boundaries (Mandatory)

1. **This is a local-only utility.** Do not add network features, sync, analytics, telemetry, or cloud services.
2. **Keep it simple.** The app is a single-tkinter-window widget. Do not introduce web frameworks, databases, or heavy dependencies.
3. **Windows-native.** The app uses Win32 API (`ctypes.windll`) for click-through mode and hotkey polling. Cross-platform support is a future non-goal for now.
4. **No secrets.** Never commit tokens, keys, credentials, or personal configuration.
5. **Prototype framing.** All documentation and messaging must honestly reflect v0.1.0 prototype maturity. No fake production claims.

## Tech Stack

- Language: Python 3.9+
- GUI: tkinter (stdlib)
- Timezone: `zoneinfo` (stdlib) + `tzdata` (pip fallback on Windows)
- Window management: `ctypes` Win32 API
- Packaging: `pyproject.toml` / `setuptools`

## Ecosystem Standards

- Repository: https://github.com/sparshsam/ecosystem-standards
- Branch naming: `<type>/<description>`
- No force-push without approval
- No secret exposure
