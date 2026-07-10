# Privacy

`ixunfei-docx-writer` runs locally and has no hosted service or telemetry.

The CLI reads local desktop-session cookies and sends user-approved Markdown or OKR content only to the tenant URL supplied by the user. Codex and Claude Code skill wrappers call the local CLI and do not implement a separate network path.

## Sensitive Local Data

The following data must be treated as private:

- exported cookie JSON files
- Markdown selected for publication
- OKR input JSON files
- private tenant URLs and identifiers
- diagnostic logs and remote error output

Cookie exports use mode `0600` on POSIX systems. Windows relies on the local user-profile ACL. Commands must not print cookie values, CSRF values, or raw private response payloads.

Delete temporary cookie and input files when they are no longer needed. Do not commit them, paste them into issues, or share them in prompts or screenshots.

Remote writes are performed only after explicit `--apply`. Users are responsible for confirming the destination, content, and authorization before applying changes.
