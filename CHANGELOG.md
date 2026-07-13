# Changelog

All notable changes to `ixunfei-docx-writer` are documented here.

Entries are human-written and release-focused. Move relevant items from `Unreleased` into a dated version section before tagging.

## Unreleased

### Changed

- Marked the project as superseded by `ixf-toolbox` and linked the legacy command migration guide.

## v0.1.0 - 2026-07-10

### Added

- Added the `ixfwrite` local execution engine for publishing Markdown as authorized i讯飞/LarkShell docx documents.
- Added dry-run-first creation and indexed modification of approved Objective / Key Result content.
- Added local macOS and experimental Windows desktop-session cookie export.
- Added secret-safe diagnostics, Codex and Claude Code skill installation, and explicit update checks.
- Added bilingual documentation, CI, smoke checks, and tagged GitHub Release packaging.

### Security

- Remote mutations require explicit `--apply`, while destructive pruning requires explicit `--prune`.
- Exported cookie files use private POSIX permissions, while Windows relies on the local user-profile ACL; diagnostic output excludes cookie values.
- Public fixtures and documentation use synthetic tenant URLs, identifiers, and content.
