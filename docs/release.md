# Release

`ixunfei-docx-writer` uses small, tagged Python package releases.

## Changelog

Every release must have a human-written, non-empty section in [`CHANGELOG.md`](../CHANGELOG.md).

Before tagging:

1. Move user-visible items from `Unreleased` into `## vX.Y.Z - YYYY-MM-DD`.
2. Confirm the version matches `pyproject.toml`.
3. Keep entries focused on supported behavior, safety changes, and migration notes.
4. Verify the section can be extracted:

```bash
python scripts/extract_changelog.py X.Y.Z CHANGELOG.md
```

The tagged Release workflow uses that exact text as the GitHub Release body.

## Local Checks

```bash
python -m compileall -q src
python -m pytest -q
python -m ruff check .
python -m build
scripts/smoke.sh
```

Inspect the wheel before publishing:

```bash
python -m zipfile -l dist/ixunfei_docx_writer-*.whl
```

The wheel must contain the Codex and Claude Code skill wrappers plus both API reference files.

## Tag

```bash
git tag vX.Y.Z
git push origin vX.Y.Z
```

After GitHub Actions completes, confirm:

- CI and Release workflows succeeded.
- The GitHub Release body matches the changelog section.
- The wheel and source distribution are attached.
- A clean wheel installation can run `ixfwrite --version`, install the skill, and complete the smoke checks.

Do not publish to PyPI until support status and privacy documentation are current.
