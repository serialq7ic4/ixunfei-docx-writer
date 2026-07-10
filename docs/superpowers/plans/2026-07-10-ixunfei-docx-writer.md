# ixunfei-docx-writer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish a sanitized, versioned `ixunfei-docx-writer` Python CLI and bundled Codex/Claude Code skill that writes Markdown documents and approved OKR content using the user's authorized local session.

**Architecture:** The `ixfwrite` CLI delegates to focused modules for cookie export, docx publishing, OKR writing, skill installation, and update checks. The Python package is the source of truth; skill wrappers call the CLI and consume its stable output and error contract. Remote calls are isolated behind functions that can be unit-tested without company endpoints.

**Tech Stack:** Python 3.11+, `requests`, optional `cryptography`/`pywin32`, `argparse`, `hatchling`, `pytest`, `ruff`, GitHub Actions.

## Global Constraints

- Repository name, package name, and skill name are `ixunfei-docx-writer`.
- CLI executable is `ixfwrite`.
- Public files contain no real tenant domains, people, member IDs, owner IDs, OKR IDs, cookie values, CSRF values, Keychain account identifiers, or private content.
- Public documentation describes supported user actions without promoting internal OKR editing mechanics.
- OKR mutations default to dry-run and require `--apply`.
- Destructive removal requires explicit `--prune`.
- Cookie values are never printed. Exported files use mode `0600` on POSIX systems; Windows relies on the current user's profile ACL.
- Do not add browser automation dependencies.
- Initial release is `v0.1.0`, and every release body comes from `CHANGELOG.md`.

---

### Task 1: Package Skeleton and CLI Contract

**Files:**
- Create: `pyproject.toml`
- Create: `src/ixunfei_docx_writer/__init__.py`
- Create: `src/ixunfei_docx_writer/cli.py`
- Create: `src/ixunfei_docx_writer/errors.py`
- Create: `tests/test_cli_contract.py`
- Create: `.gitignore`

**Interfaces:**
- Produces: `ixunfei_docx_writer.__version__: str`
- Produces: `ixunfei_docx_writer.cli.build_parser() -> argparse.ArgumentParser`
- Produces: `ixunfei_docx_writer.cli.main(argv: list[str] | None = None) -> int`
- Produces: `ixunfei_docx_writer.errors.fail(*, error_type: str, subtype: str, message: str, hint: str, retryable: bool = False) -> NoReturn`

- [ ] **Step 1: Write failing CLI tests**

```python
def test_version_prints_package_version(capsys):
    assert cli.main(["--version"]) == 0
    assert capsys.readouterr().out.strip() == "ixfwrite 0.1.0"


def test_parser_exposes_required_command_groups():
    parser = cli.build_parser()
    help_text = parser.format_help()
    for command in ("docx", "okr", "cookies", "doctor", "setup", "update"):
        assert command in help_text


def test_fail_prints_machine_readable_error(capsys):
    with pytest.raises(SystemExit) as exc:
        errors.fail(
            error_type="usage",
            subtype="bad_args",
            message="missing input",
            hint="pass a file",
        )
    assert exc.value.code == 2
    payload = json.loads(capsys.readouterr().err.strip().splitlines()[-1])
    assert payload["error"]["subtype"] == "bad_args"
```

- [ ] **Step 2: Run tests and verify RED**

Run: `python -m pytest tests/test_cli_contract.py -q`

Expected: collection/import failure because `ixunfei_docx_writer` does not exist.

- [ ] **Step 3: Implement the package skeleton**

`pyproject.toml` defines version `0.1.0`, Python `>=3.11`, Apache-2.0, runtime dependency `requests>=2.31`, dev dependencies `pytest`, `ruff`, `build`, and console script:

```toml
[project.scripts]
ixfwrite = "ixunfei_docx_writer.cli:main"
```

`cli.py` exposes nested command groups without implementing remote behavior yet. `errors.py` prints a human-readable line and a final compact JSON error record.

- [ ] **Step 4: Run tests and verify GREEN**

Run: `python -m pytest tests/test_cli_contract.py -q`

Expected: all Task 1 tests pass.

- [ ] **Step 5: Commit**

```bash
git add pyproject.toml .gitignore src tests/test_cli_contract.py
git commit -m "feat: scaffold writer cli"
```

---

### Task 2: Cookie Export and Diagnostics

**Files:**
- Create: `src/ixunfei_docx_writer/cookies/__init__.py`
- Create: `src/ixunfei_docx_writer/cookies/common.py`
- Create: `src/ixunfei_docx_writer/cookies/macos_larkshell.py`
- Create: `src/ixunfei_docx_writer/cookies/windows_larkshell.py`
- Create: `tests/test_cookie_providers.py`
- Create: `tests/test_doctor.py`
- Modify: `src/ixunfei_docx_writer/cli.py`

**Interfaces:**
- Produces: `load_cookie_objects(path: Path) -> list[dict[str, object]]`
- Produces: `export_cookies(output: Path, provider: str, **options) -> dict[str, object]`
- Produces: `find_macos_keychain_password(service: str, account: str = "") -> str`
- Produces: `doctor(cookies_path: Path) -> dict[str, object]`

- [ ] **Step 1: Write failing cookie and doctor tests**

Tests assert:

```python
def test_macos_keychain_lookup_does_not_require_account(monkeypatch):
    calls = []
    monkeypatch.setattr(subprocess, "check_output", lambda command, **_: calls.append(command) or "secret\n")
    assert find_macos_keychain_password("Suite App Safe Storage") == "secret"
    assert "-a" not in calls[0]


def test_exported_cookie_file_is_private(tmp_path):
    output = tmp_path / "cookies.json"
    write_cookie_json(output, [{"name": "_csrf_token", "value": "secret"}])
    assert stat.S_IMODE(output.stat().st_mode) == 0o600


def test_doctor_reports_names_not_values(tmp_path):
    # JSON output includes cookie names and booleans, never "secret-value".
```

- [ ] **Step 2: Run tests and verify RED**

Run: `python -m pytest tests/test_cookie_providers.py tests/test_doctor.py -q`

Expected: imports fail because cookie modules do not exist.

- [ ] **Step 3: Implement providers and diagnostics**

Port the reader project's tested macOS and Windows providers, changing macOS Keychain discovery to omit the account argument unless the caller explicitly supplies one. Keep all platform-specific imports lazy.

Add CLI commands:

```text
ixfwrite cookies export --provider auto --output <path>
ixfwrite doctor --cookies <path> --json
```

- [ ] **Step 4: Run tests and verify GREEN**

Run: `python -m pytest tests/test_cookie_providers.py tests/test_doctor.py -q`

Expected: all Task 2 tests pass and no output contains cookie values.

- [ ] **Step 5: Commit**

```bash
git add src/ixunfei_docx_writer/cookies src/ixunfei_docx_writer/cli.py tests
git commit -m "feat: add local session export"
```

---

### Task 3: Markdown to Docx Writer

**Files:**
- Create: `src/ixunfei_docx_writer/docx.py`
- Create: `tests/test_docx_writer.py`
- Create: `tests/fixtures/sample.md`
- Modify: `src/ixunfei_docx_writer/cli.py`
- Create: `references/ixunfei-docx-api.md`

**Interfaces:**
- Produces: `parse_markdown(markdown: str) -> tuple[str, list[Spec]]`
- Produces: `build_blocks(specs: list[Spec], page_id: str, author: str) -> tuple[list[str], dict[str, object]]`
- Produces: `publish_markdown(config: DocxPublishConfig) -> dict[str, object]`
- CLI: `ixfwrite docx publish <markdown> --base-url <url> [--apply]`

- [ ] **Step 1: Write failing parser and configuration tests**

Tests cover headings, paragraphs, bullets, ordered lists, fenced multiline code, tables, quotes, and callouts. Add privacy assertions:

```python
def test_docx_publish_requires_tenant_base_url(tmp_path):
    parser = cli.build_parser()
    with pytest.raises(SystemExit):
        parser.parse_args(["docx", "publish", str(tmp_path / "note.md")])


def test_member_id_defaults_to_authenticated_root_author():
    assert resolve_member_id("", {"data": {"author": "author-1"}}) == "author-1"
```

- [ ] **Step 2: Run tests and verify RED**

Run: `python -m pytest tests/test_docx_writer.py -q`

Expected: imports fail because `docx.py` does not exist.

- [ ] **Step 3: Implement docx publishing**

Port parser and block construction from the backed-up skill. Remove real `DEFAULT_BASE_URL` and `DEFAULT_MEMBER_ID`. Require `--base-url`, derive member ID from the authenticated root block, allow `--member-id` only as an explicit override, and retain post-write read-back verification.

The command performs no network mutation unless `--apply` is present. Dry-run prints title and block counts.

- [ ] **Step 4: Run tests and verify GREEN**

Run: `python -m pytest tests/test_docx_writer.py -q`

Expected: all Task 3 tests pass.

- [ ] **Step 5: Commit**

```bash
git add src/ixunfei_docx_writer/docx.py src/ixunfei_docx_writer/cli.py tests/test_docx_writer.py references
git commit -m "feat: add markdown docx writer"
```

---

### Task 4: OKR Writer

**Files:**
- Create: `src/ixunfei_docx_writer/okr.py`
- Create: `tests/test_okr_writer.py`
- Create: `tests/fixtures/okr.json`
- Modify: `src/ixunfei_docx_writer/cli.py`
- Create: `references/ixunfei-okr-api-analysis.md`

**Interfaces:**
- Produces: `ObjectiveSpec(objective: str, krs: list[str])`
- Produces: `parse_specs(path: Path) -> list[ObjectiveSpec]`
- Produces: `write_okr(config: OkrWriteConfig) -> dict[str, object]`
- Produces: `write_target_objective_index(session: Any, base_url: str, okr_url: str, okr_id: str, spec: ObjectiveSpec, index: int, prune: bool, conn_uuid: str) -> dict[str, object]`
- CLI: `ixfwrite okr write --url <url> --input <json> [--objective-index N] [--prune] [--apply]`

- [ ] **Step 1: Write failing OKR tests**

Port the existing payload-contract tests and add the missing published-update regression:

```python
def test_existing_published_objective_enters_edit_state_before_update(monkeypatch):
    calls = []
    existing = {"id": "o3", "objective": "old O3", "krs": [{"id": "kr3", "text": "old KR3"}]}
    spec = okr.ObjectiveSpec("new O3", ["new KR3"])
    monkeypatch.setattr(okr, "enable_objective_draft", lambda *a, **k: calls.append("enable"))
    monkeypatch.setattr(okr, "update_objective_text", lambda *a, **k: calls.append("objective"))
    monkeypatch.setattr(okr, "replace_target_krs", lambda *a, **k: calls.append("krs"))
    monkeypatch.setattr(okr, "publish_objective", lambda *a, **k: calls.append("publish"))
    monkeypatch.setattr(
        okr,
        "verify_target_and_preserved_neighbors",
        lambda *a, **k: {"objective": "new O3", "krs": [{"text": "new KR3"}]},
    )
    okr.update_existing_target(
        session=object(),
        base_url="https://tenant.example.test",
        okr_url="https://tenant.example.test/okr/user/example/?okrId=example",
        okr_id="example",
        existing=existing,
        spec=spec,
        index=3,
        before_state=[
            {"id": "o1", "objective": "O1", "krs": []},
            {"id": "o2", "objective": "O2", "krs": []},
            existing,
        ],
        conn_uuid="conn-1",
    )
    assert calls == ["enable", "objective", "krs", "publish"]


def test_indexed_update_preserves_other_objectives():
    before = [
        {"id": "o1", "objective": "O1", "krs": [{"id": "k1", "text": "K1"}]},
        {"id": "o2", "objective": "O2", "krs": [{"id": "k2", "text": "K2"}]},
        {"id": "o3", "objective": "old O3", "krs": [{"id": "k3", "text": "old K3"}]},
    ]
    after = [
        before[0],
        before[1],
        {"id": "o3", "objective": "new O3", "krs": [{"id": "k3", "text": "new K3"}]},
    ]
    assert okr.non_target_objectives(before, 3) == okr.non_target_objectives(after, 3)
```

Tests also cover blank input rejection, maximum four KRs, version refresh, zoned editor payloads, create/delete/order endpoints, CSRF header generation, and secret-safe errors.

- [ ] **Step 2: Run tests and verify RED**

Run: `python -m pytest tests/test_okr_writer.py -q`

Expected: imports fail because `okr.py` does not exist.

- [ ] **Step 3: Implement OKR writing**

Port the existing API writer into `okr.py`, split helpers by responsibility, and add an explicit update path for existing published Objectives:

```python
def update_existing_target(
    *,
    session: Any,
    base_url: str,
    okr_url: str,
    okr_id: str,
    existing: dict[str, Any],
    spec: ObjectiveSpec,
    index: int,
    before_state: list[dict[str, Any]],
    conn_uuid: str,
) -> dict[str, Any]:
    cache = DraftVersionCache()
    objective_id = str(existing["id"])
    enable_objective_draft(
        session,
        base_url,
        okr_url,
        okr_id,
        objective_id,
        conn_uuid,
        cache,
    )
    update_objective_text(
        session,
        base_url,
        okr_url,
        okr_id,
        objective_id,
        spec.objective,
        conn_uuid,
        cache,
    )
    deleted_kr_ids = replace_target_krs(
        session=session,
        base_url=base_url,
        okr_url=okr_url,
        okr_id=okr_id,
        objective_id=objective_id,
        target_krs=spec.krs,
        conn_uuid=conn_uuid,
        version_cache=cache,
    )
    publish_objective(
        session,
        base_url,
        okr_url,
        okr_id,
        objective_id,
        conn_uuid,
        cache,
        delete_kr_ids=deleted_kr_ids,
    )
    return verify_target_and_preserved_neighbors(
        session=session,
        base_url=base_url,
        okr_url=okr_url,
        okr_id=okr_id,
        index=index,
        spec=spec,
        before_state=before_state,
    )
```

Keep dry-run as the default. Use the target URL origin instead of a hardcoded tenant. Avoid printing Objective/KR IDs unless `--json` output requires a redacted structural summary.

- [ ] **Step 4: Run tests and verify GREEN**

Run: `python -m pytest tests/test_okr_writer.py -q`

Expected: all Task 4 tests pass.

- [ ] **Step 5: Commit**

```bash
git add src/ixunfei_docx_writer/okr.py src/ixunfei_docx_writer/cli.py tests/test_okr_writer.py references
git commit -m "feat: add okr writer"
```

---

### Task 5: Skill Packaging and Explicit Updates

**Files:**
- Create: `src/ixunfei_docx_writer/setup.py`
- Create: `src/ixunfei_docx_writer/update.py`
- Create: `skills/codex/ixunfei-docx-writer/SKILL.md`
- Create: `skills/codex/ixunfei-docx-writer/agents/openai.yaml`
- Create: `skills/claude-code/ixunfei-docx-writer/SKILL.md`
- Create: `tests/test_setup.py`
- Create: `tests/test_update.py`
- Modify: `src/ixunfei_docx_writer/cli.py`
- Modify: `pyproject.toml`

**Interfaces:**
- Produces: `install_skill_wrappers(project_root, home, runtimes, force, env) -> dict[str, object]`
- Produces: `check_latest_release(repo: str) -> dict[str, object]`
- CLI: `ixfwrite setup skills --runtimes auto --json`
- CLI: `ixfwrite update check --json`
- CLI: `ixfwrite update skills --runtimes auto --json`

- [ ] **Step 1: Write failing setup and update tests**

Tests assert correct destination paths, no overwrite without `--force`, exact renamed skill metadata, package resource availability, semantic version comparison, and upgrade commands referencing the writer release wheel.

- [ ] **Step 2: Run tests and verify RED**

Run: `python -m pytest tests/test_setup.py tests/test_update.py -q`

Expected: imports fail because setup/update modules and skill resources do not exist.

- [ ] **Step 3: Implement setup, update, and thin skills**

Skill wrappers invoke `ixfwrite` and do not duplicate writer logic. Configure Hatch `force-include` so top-level `skills/` and `references/` are packaged under `ixunfei_docx_writer/_resources/`.

The Codex skill frontmatter is:

```yaml
---
name: ixunfei-docx-writer
description: Use when publishing local Markdown into an authorized i讯飞/LarkShell docx document, or writing approved Objective and Key Result content into an i讯飞 OKR page.
---
```

- [ ] **Step 4: Run tests and verify GREEN**

Run: `python -m pytest tests/test_setup.py tests/test_update.py -q`

Expected: all Task 5 tests pass.

- [ ] **Step 5: Commit**

```bash
git add src/ixunfei_docx_writer pyproject.toml skills tests/test_setup.py tests/test_update.py
git commit -m "feat: package writer skills"
```

---

### Task 6: Public Documentation, CI, and Release Changelog

**Files:**
- Create: `README.md`
- Create: `README.en.md`
- Create: `CHANGELOG.md`
- Create: `PRIVACY.md`
- Create: `SECURITY.md`
- Create: `CONTRIBUTING.md`
- Create: `CONTRIBUTING.en.md`
- Create: `LICENSE`
- Create: `docs/release.md`
- Create: `docs/supported-platforms.md`
- Create: `scripts/extract_changelog.py`
- Create: `scripts/smoke.sh`
- Create: `.github/workflows/ci.yml`
- Create: `.github/workflows/release.yml`
- Create: `.github/ISSUE_TEMPLATE/bug_report.md`
- Create: `.github/ISSUE_TEMPLATE/feature_request.md`
- Create: `.github/ISSUE_TEMPLATE/config.yml`
- Create: `.github/PULL_REQUEST_TEMPLATE.md`
- Create: `tests/test_release_notes.py`

**Interfaces:**
- Produces: `extract_version_section(markdown: str, version: str) -> str`
- Release workflow builds wheel/sdist and uses extracted `v0.1.0` changelog as GitHub Release body.

- [ ] **Step 1: Write failing release-note tests**

```python
def test_extracts_exact_version_section():
    markdown = "# Changelog\n\n## v0.1.0 - 2026-07-10\n\n### Added\n\n- First release.\n\n## v0.0.1\n"
    assert extract_version_section(markdown, "0.1.0") == "### Added\n\n- First release."


def test_missing_version_fails():
    with pytest.raises(ValueError, match="version section not found"):
        extract_version_section("# Changelog\n", "0.1.0")
```

- [ ] **Step 2: Run tests and verify RED**

Run: `python -m pytest tests/test_release_notes.py -q`

Expected: import failure because the extractor does not exist.

- [ ] **Step 3: Add public project files and workflows**

Document skill-first installation, local privacy, explicit updates, command reference, platform status, and development checks. Do not include real URLs or IDs, and do not use the internal OKR lifecycle as promotional copy.

Release workflow:

1. Validate tag matches package version.
2. Run tests and lint.
3. Build wheel and source distribution.
4. Run `scripts/extract_changelog.py`.
5. Create GitHub Release with `body_path`.
6. Attach wheel and source distribution.

- [ ] **Step 4: Run tests and verify GREEN**

Run: `python -m pytest tests/test_release_notes.py -q`

Expected: all Task 6 tests pass.

- [ ] **Step 5: Commit**

```bash
git add README* CHANGELOG.md PRIVACY.md SECURITY.md CONTRIBUTING* LICENSE docs scripts .github tests/test_release_notes.py
git commit -m "docs: prepare public writer release"
```

---

### Task 7: Full Verification, Local Migration, and GitHub Release

**Files:**
- Modify only files required to fix verification failures.
- Install generated package and skill into local user paths.

**Interfaces:**
- Consumes all prior tasks.
- Produces public GitHub repository `serialq7ic4/ixunfei-docx-writer`.
- Produces tag and GitHub Release `v0.1.0`.

- [ ] **Step 1: Run complete local verification**

```bash
python -m compileall -q src
python -m pytest -q
python -m ruff check .
python -m build
scripts/smoke.sh
```

Expected: all commands exit `0`.

- [ ] **Step 2: Run repository privacy scan**

```bash
: "${IXFWRITE_PRIVATE_SCAN_PATTERN:?set a local private-data deny-list regex}"
rg -n --hidden --glob '!.git/**' --glob '!dist/**' \
  "$IXFWRITE_PRIVATE_SCAN_PATTERN" .
```

Expected: no matches. Keep the private deny-list outside the repository.

- [ ] **Step 3: Install and verify the new skill**

```bash
python -m pip install --force-reinstall "dist/ixunfei_docx_writer-0.1.0-py3-none-any.whl[crypto]"
ixfwrite setup skills --runtimes codex --force --json
ixfwrite --version
ixfwrite docx publish tests/fixtures/sample.md --base-url https://tenant.example.test --dry-run
python -c "from pathlib import Path; from ixunfei_docx_writer.okr import parse_specs; assert len(parse_specs(Path('tests/fixtures/okr.json'))) == 1"
```

Expected: version `0.1.0`; both write commands complete dry-run without network mutation.

- [ ] **Step 4: Remove the renamed predecessor after verification**

```bash
test -d ~/.codex/skills/ixunfei-docx-writer
rm -rf ~/.codex/skills/ixunfei-docx-publisher
```

Expected: new skill exists, old skill is removed, and the timestamped backup remains in `~/Documents`.

- [ ] **Step 5: Commit verification fixes and release metadata**

```bash
git add -A
git commit -m "chore: release v0.1.0"
```

Skip the commit only if the worktree is already clean after prior commits.

- [ ] **Step 6: Create and push the public repository**

```bash
gh repo create serialq7ic4/ixunfei-docx-writer --public --source=. --remote=origin --push
git tag v0.1.0
git push origin v0.1.0
```

- [ ] **Step 7: Verify GitHub Actions and Release**

```bash
gh run list --repo serialq7ic4/ixunfei-docx-writer --limit 10
gh release view v0.1.0 --repo serialq7ic4/ixunfei-docx-writer
```

Expected: CI and release workflow succeed; Release includes changelog text, wheel, and source distribution.
