# Supported Platforms

`ixfwrite` targets desktop i讯飞/LarkShell environments with a local authenticated session. The CLI owns cookie export, diagnostics, and writing; Codex and Claude Code wrappers call the CLI.

| Platform | Status | Notes |
|---|---|---|
| macOS | Tier 1 | `ixfwrite cookies export --provider auto` reads the local Chromium profile and decrypts cookies with Keychain. |
| Windows | CI-tested / experimental | `ixfwrite cookies export --provider windows-larkshell` reads the local Chromium profile and decrypts cookies with DPAPI through `pywin32`; more live desktop validation is required. |

Linux desktop-session export is not supported because i讯飞 does not ship a Linux desktop client. The pure parsing and dry-run components may still work, but authenticated writing requires a supported cookie source.

## Windows

Install with:

```powershell
python -m pip install "ixunfei-docx-writer[windows]"
ixfwrite cookies export --provider windows-larkshell --output %TEMP%\ixunfei_writer_cookies.json
ixfwrite doctor --json --cookies %TEMP%\ixunfei_writer_cookies.json
```

Exported cookie files are sensitive. Do not log, screenshot, commit, or retain them longer than needed.
Windows does not expose POSIX `0600` mode bits; cookie files rely on the current user's profile ACL.
