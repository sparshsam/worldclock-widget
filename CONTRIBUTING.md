# Contributing

Thanks for your interest in the World Clock Widget.

## Prerequisites

- Python 3.9+
- Familiarity with tkinter and Windows desktop development

## Getting started

```bash
git clone https://github.com/sparshsam/worldclock-widget.git
cd worldclock-widget
pip install -e ".[dev]"
```

## Standards

- **Branch naming:** `<type>/<description>` (e.g. `feat/opacity-control`, `fix/theme-bug`)
- **Commits:** Clear, descriptive messages. No force-push to `main` without approval.
- **Lint:** Run `ruff check src/` before committing (`pip install -e ".[dev]"` installs ruff).
- **Type checking:** Not yet enforced — optional with `mypy` / `pyright` if set up locally.
- **Secrets:** Never commit API keys, tokens, or credentials.

## Pull request process

1. Open an issue describing the change (bug, feature, improvement).
2. Create a branch from `main`.
3. Make your changes.
4. Run a syntax check: `python -m compileall src/`
5. Open a PR against `main` with a clear description.

## Testing

There are no automated tests yet. Manual verification is the current standard:

```bash
python -m worldclock_widget
```

## License

By contributing, you agree that your contributions will be licensed under the
AGPL-3.0 license.
