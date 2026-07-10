# Contributing

**English** | [简体中文](CONTRIBUTING.md)

Thanks for improving `ixunfei-docx-writer`. Because this project mutates private documents and OKRs, contributions must satisfy correctness, reviewability, and data-safety requirements.

## Good Contribution Areas

- Markdown-to-docx format support and read-back verification.
- Objective / KR creation, updates, ordering, and safety checks.
- macOS / Windows local cookie export reliability.
- Error contracts, diagnostics, install, update, and release workflows.
- Documentation and synthetic test fixtures.

Hosted services, telemetry, background daemons, browser automation, and permission-bypassing approaches are out of scope by default.

## Privacy Rules

Do not include cookies, CSRF values, full private URLs, people, real internal identifiers, raw internal responses, or private content in issues, pull requests, commits, tests, logs, or screenshots.

Tests must use synthetic hosts, identifiers, and text. Reduce real failures to minimal anonymized fixtures.

## Development

```bash
python -m pip install -e ".[crypto,dev]"
python -m compileall -q src
python -m pytest -q
python -m ruff check .
python -m build
scripts/smoke.sh
```

Write a failing test before implementing behavior changes. Update documentation and `CHANGELOG.md` for user-visible changes.

## Pull Requests

Describe:

- The problem and user-visible change.
- Whether actual remote writes or deletion are affected.
- Tests covering the behavior and their results.
- Privacy and redaction checks.

Skills must remain thin wrappers around `ixfwrite` rather than duplicating remote write logic.
