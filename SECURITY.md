# Security Policy

## Scope

This is a local desktop widget with no network features. Security concerns are limited to:

- Malicious timezone strings from the IANA database (none known)
- Config file integrity (`clock_config.json` is user-local JSON)

## Reporting

If you discover a security issue, please report it privately — do not open a public issue.

Preferred path: GitHub's private vulnerability reporting (Security tab → **Report a vulnerability**).

Alternative: email **sparshsam@gmail.com** directly.

Include: a clear description of the issue, reproduction steps, your operating system, and the expected impact.

## Supported versions

| Version | Supported |
|---------|-----------|
| >= 0.1.0 | Yes |
| < 0.1.0 | No |

## Best practices for users

- Only install this widget from the official GitHub repository.
- Review `clock_config.json` if manually editing — invalid JSON is silently reset.
- No secrets, tokens, or credentials should ever be stored in this project's files.
