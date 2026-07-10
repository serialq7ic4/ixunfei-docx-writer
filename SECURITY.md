# Security

`ixunfei-docx-writer` is a local mutation tool. It reuses cookies from a user-authorized i讯飞/LarkShell desktop session to write content to documents and OKR pages that the user can already edit.

## Safety Defaults

- Remote write commands default to dry-run.
- Actual mutation requires explicit `--apply`.
- Destructive pruning requires explicit `--prune`.
- Indexed OKR updates verify that non-target Objectives are preserved.
- Cookie exports use mode `0600` on POSIX systems; Windows relies on the local user-profile ACL.
- Diagnostics and errors must not print secrets or raw private payloads.

## Sensitive Data

Do not share:

- cookie files or cookie values
- CSRF tokens
- full private document or OKR URLs
- account, member, document, Objective, KR, or OKR identifiers
- raw internal API responses
- private Markdown or OKR content

## Reporting

When reporting an issue, include the OS, Python version, `ixfwrite --version`, and redacted command output. Replace private hosts and identifiers with synthetic placeholders.

Never attach cookie files, raw network captures, private screenshots, or internal response bodies to public issues.
