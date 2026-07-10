# ixunfei-docx-writer Design

## Goal

Create a public `ixunfei-docx-writer` project that packages the existing
`ixunfei-docx-publisher` capabilities as a versioned Python CLI and installable
Codex/Claude Code skill.

The project supports:

- Publishing a local Markdown file as an i讯飞/LarkShell docx document.
- Creating or updating approved Objective and Key Result content on an OKR page.
- Exporting the local desktop login session required by those operations.
- Installing and refreshing the bundled agent skill.
- Checking GitHub Releases for explicit user-controlled updates.

## Project Shape

The repository follows the established `ixunfei-docx-reader` layout:

```text
ixunfei-docx-writer/
├── src/ixunfei_docx_writer/
├── tests/
├── skills/codex/ixunfei-docx-writer/
├── skills/claude-code/ixunfei-docx-writer/
├── docs/
├── scripts/
├── .github/workflows/
├── pyproject.toml
├── README.md
├── README.en.md
├── CHANGELOG.md
├── PRIVACY.md
├── SECURITY.md
└── LICENSE
```

The Python package is the implementation source of truth. Skill files remain
thin wrappers that invoke the installed CLI and follow its structured error
output.

## CLI

The executable is `ixfwrite`.

Primary commands:

```text
ixfwrite docx publish <markdown>
ixfwrite okr write --url <okr-url> --input <json>
ixfwrite cookies export
ixfwrite doctor
ixfwrite setup skills
ixfwrite update check
ixfwrite update skills
ixfwrite --version
```

Mutation commands default to dry-run where an operation can change existing
content. The caller must pass `--apply` for an actual OKR write. Destructive
pruning remains opt-in.

## Components

`docx.py` owns Markdown parsing, docx block construction, remote creation,
write submission, and post-write verification.

`okr.py` owns OKR input validation, Objective/KR mutations, ordering,
publication, and read-back verification. Updating one Objective must preserve
all non-target Objectives.

`cookies/` owns local desktop cookie discovery and export. macOS is Tier 1.
Windows support is included where it can follow the reader project's tested
provider implementation and remains documented as experimental until verified
against a real desktop session.

`setup.py` installs packaged Codex and Claude Code skill wrappers. It supports
explicit overwrite for updates and never modifies unrelated skills.

`update.py` checks the latest GitHub Release and prints an explicit upgrade
command. It does not silently install updates.

`cli.py` provides stable commands, exit codes, and JSON error records suitable
for agent callers.

## Authentication and Privacy

The repository must not contain real tenant domains, owner IDs, OKR IDs,
member IDs, employee names, passwords, cookies, CSRF values, Keychain account
identifiers, or private document content.

Configuration rules:

- Derive the tenant origin from a provided OKR URL where possible.
- Require a tenant base URL for docx publishing instead of shipping a real
  organization default.
- Discover the docx member/author identifier from authenticated page state;
  retain an explicit override only for diagnostics.
- Discover the macOS Keychain item by service, with an optional account
  override; do not ship a machine-specific account identifier.
- Store exported cookies with mode `0600` on POSIX systems; on Windows rely on the current user's profile ACL. Never print values.
- Redact private URL path identifiers and remote payloads from errors.

## Documentation Policy

Public README, changelog, release notes, and skill instructions describe
supported user actions, safety guarantees, and command usage.

They do not promote or repeatedly explain the internal OKR editing lifecycle.
That behavior belongs in implementation code, focused tests, and maintenance
references where necessary.

## Tests

All remote behavior is unit-tested without live company endpoints.

Required coverage:

- Markdown parsing and docx block payload construction.
- Tenant/member configuration with no private defaults.
- Cookie export discovery and secret-safe diagnostics.
- OKR input validation and mutation payload contracts.
- Creating a new Objective with KRs.
- Updating a published Objective or KR and publishing the resulting changes.
- Preserving non-target Objectives during indexed updates.
- CLI exit codes and final JSON error contract.
- Skill installation and update behavior.
- Release changelog extraction.
- Repository secret scan for known private identifier patterns.

A manual smoke test may use an authorized local session before release, but no
private URL, identifier, payload, or output is committed.

## Release Strategy

The new repository starts at `v0.1.0`.

Use semantic versioning while the project is pre-1.0:

- Patch releases for fixes, documentation corrections, and compatible safety
  improvements.
- Minor releases for new commands, new supported write operations, or material
  installation changes.
- No release for internal-only commits that do not affect distributed users.

Every release moves entries from `Unreleased` into a dated version section in
`CHANGELOG.md`. The release workflow extracts that exact section and uses it as
the GitHub Release body, then attaches the wheel and source distribution.

## Migration

Development begins from the backed-up local publisher skill, but files are
copied into the new package selectively rather than publishing the local
virtual environment or generated caches.

After the package, CLI, and skill pass verification:

1. Install `ixunfei-docx-writer` into the local Python environment.
2. Install the new Codex skill at
   `~/.codex/skills/ixunfei-docx-writer`.
3. Verify Markdown dry-run and OKR dry-run through the new CLI.
4. Remove the old `~/.codex/skills/ixunfei-docx-publisher` directory only after
   the new installation is confirmed.
5. Retain the timestamped archive in `~/Documents` for rollback.

## Definition of Done

- The project contains no known private organization or user identifiers.
- Unit tests, lint, compile, build, and smoke checks pass locally.
- The packaged wheel contains both agent skill wrappers and required
  references.
- The renamed Codex skill is installed and the old skill is removed after
  verification.
- The public GitHub repository is created on `main`.
- `v0.1.0` is tagged and its GitHub Release includes changelog text, wheel, and
  source distribution.
