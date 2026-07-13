# ixunfei-docx-writer

**English** | [简体中文](README.md)

> **Maintenance status: superseded by `ixf-toolbox`.** New installs and future
> feature work should use [`ixf-toolbox`](https://github.com/serialq7ic4/ixf-toolbox).
> See the
> [`docs/migration-from-legacy.md`](https://github.com/serialq7ic4/ixf-toolbox/blob/main/docs/migration-from-legacy.md)
> command mapping. This repository keeps the final `ixfwrite` implementation for
> historical compatibility and is not expected to receive new features.

Let Codex, Claude Code, and other local coding agents publish Markdown as authorized i讯飞/LarkShell docx documents or write approved Objective / Key Result content into OKR pages.

> Built for Codex / Claude Code usage, with `ixfwrite` as the local execution engine. It reuses the local desktop session, runs no hosted service, sends no telemetry, and requires no Open Platform app.

`ixunfei-docx-writer` is installed as a Codex / Claude Code skill by default. The Python package is the implementation source of truth; skill wrappers call `ixfwrite`.

- Publish local Markdown as a new docx document.
- Create or update a selected OKR Objective and its Key Results.
- Default to dry-run; remote mutation requires explicit `--apply`.
- Reuse the local i讯飞/LarkShell desktop login session.
- Install and explicitly refresh Codex / Claude Code skills.
- Keep cookies and diagnostics local.

This project is not a browser extension, daemon, synchronization service, or bulk migration tool.

## Install

Codex:

```bash
python -m pip install "ixunfei-docx-writer[crypto] @ https://github.com/serialq7ic4/ixunfei-docx-writer/releases/download/v0.1.0/ixunfei_docx_writer-0.1.0-py3-none-any.whl"
ixfwrite setup skills --runtimes codex --json
ixfwrite --version
```

Claude Code:

```bash
python -m pip install "ixunfei-docx-writer[crypto] @ https://github.com/serialq7ic4/ixunfei-docx-writer/releases/download/v0.1.0/ixunfei_docx_writer-0.1.0-py3-none-any.whl"
ixfwrite setup skills --runtimes claude-code --json
ixfwrite --version
```

Use `[windows]` instead of `[crypto]` on Windows. Windows cookie export is CI-tested but remains experimental on real desktop sessions.

## Agent Usage

After installing the skill, ask the agent to publish a local Markdown file:

> Use ixunfei-docx-writer to publish `notes/review.md` to `https://tenant.example.test`. Show the dry-run first and only apply after confirmation.

For OKR updates:

> Use ixunfei-docx-writer to write the approved O3 and three KRs to this OKR page. Only modify O3 and show the dry-run plan first.

Review dry-run output before every remote write.

## Manual Flow

Export the local session:

```bash
ixfwrite cookies export \
  --provider auto \
  --output /tmp/ixunfei_writer_cookies.json

ixfwrite doctor \
  --json \
  --cookies /tmp/ixunfei_writer_cookies.json
```

Publish Markdown:

```bash
ixfwrite docx publish notes/review.md \
  --base-url https://tenant.example.test

ixfwrite docx publish notes/review.md \
  --base-url https://tenant.example.test \
  --cookies /tmp/ixunfei_writer_cookies.json \
  --apply
```

Write one Objective by index:

```bash
ixfwrite okr write \
  --url "https://tenant.example.test/okr/user/example/?okrId=example" \
  --input okr.json \
  --cookies /tmp/ixunfei_writer_cookies.json \
  --objective-index 3
```

Add `--apply` after reviewing the planned changes. `--prune` is destructive and should only be used when removal is explicitly intended.

## Commands

| Command | Purpose |
|---|---|
| `ixfwrite docx publish` | Publish Markdown as a docx document |
| `ixfwrite okr write` | Create or update Objective / KR content |
| `ixfwrite cookies export` | Export the local desktop session |
| `ixfwrite doctor` | Inspect cookie metadata without printing values |
| `ixfwrite setup skills` | Install Codex / Claude Code skills |
| `ixfwrite update check` | Check the latest GitHub Release |
| `ixfwrite update skills` | Refresh skills from the installed package |
| `ixfwrite --version` | Print the version |

## Updates

Updates are explicit:

```bash
ixfwrite update check
ixfwrite update skills --runtimes auto --json
```

`update skills` refreshes skill wrappers only; it does not upgrade the Python package.

## Platforms

| Platform | Status | Notes |
|---|---|---|
| macOS | Tier 1 | Reads the local LarkShell profile and decrypts cookies with Keychain. |
| Windows | CI-tested / experimental | Uses DPAPI and `pywin32`; more live desktop validation is required. |

Linux desktop-session export is not supported. See [`docs/supported-platforms.md`](docs/supported-platforms.md).

## Privacy And Security

- Actual writes go only to the user-provided authorized tenant URL.
- Exported cookie files use mode `0600` on POSIX systems; Windows relies on the user-profile ACL. Commands do not print cookie values.
- Remote mutations default to dry-run and require explicit `--apply`.
- Do not commit cookies, full private URLs, internal responses, private documents, or OKR content.
- Confirm write permission before targeting a document or OKR page.

See [`PRIVACY.md`](PRIVACY.md) and [`SECURITY.md`](SECURITY.md).

## Development

```bash
git clone https://github.com/serialq7ic4/ixunfei-docx-writer.git
cd ixunfei-docx-writer
python -m pip install -e ".[crypto,dev]"
python -m compileall -q src
python -m pytest -q
python -m ruff check .
python -m build
scripts/smoke.sh
```

See [`CHANGELOG.md`](CHANGELOG.md), [`docs/release.md`](docs/release.md), and [`CONTRIBUTING.en.md`](CONTRIBUTING.en.md).
