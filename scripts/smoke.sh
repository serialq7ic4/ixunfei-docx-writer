#!/bin/sh
set -eu

python -m compileall -q src
python -m pytest -q
ixfwrite --version
ixfwrite setup skills --runtimes none --json >/dev/null
ixfwrite docx publish tests/fixtures/sample.md \
  --base-url https://tenant.example.test \
  --dry-run >/dev/null
python -c "from pathlib import Path; from ixunfei_docx_writer.okr import parse_specs; assert len(parse_specs(Path('tests/fixtures/okr.json'))) == 1"
python scripts/extract_changelog.py 0.1.0 CHANGELOG.md >/dev/null
