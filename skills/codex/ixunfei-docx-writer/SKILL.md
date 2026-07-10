---
name: ixunfei-docx-writer
description: Use when publishing local Markdown into an authorized i讯飞/LarkShell docx document, or writing approved Objective and Key Result content into an i讯飞 OKR page.
---

# ixunfei-docx-writer

Use `ixfwrite` as the implementation source of truth.

## Publish Markdown

Run a local dry-run first:

```bash
ixfwrite docx publish "/path/to/note.md" \
  --base-url "https://<tenant-host>" \
  --dry-run
```

After the title and block counts match the requested document, publish it:

```bash
ixfwrite docx publish "/path/to/note.md" \
  --base-url "https://<tenant-host>" \
  --apply
```

Return the final document URL from the JSON output.

## Write OKR Content

Only write Objective and KR text that the user has provided or approved. Use:

```json
{
  "objectives": [
    {
      "objective": "Objective text",
      "krs": ["KR text", "KR text"]
    }
  ]
}
```

Run a dry-run and inspect `actions`:

```bash
ixfwrite okr write \
  --url "<okr-page-url>" \
  --input "/path/to/okr.json" \
  --objective-index 3 \
  --dry-run
```

Apply only after the exact target and text are confirmed:

```bash
ixfwrite okr write \
  --url "<okr-page-url>" \
  --input "/path/to/okr.json" \
  --objective-index 3 \
  --apply
```

Use `--prune` only when the user explicitly requests deletion of unrelated
Objective or KR content.

## Local Session

If the cookie file is missing or expired:

```bash
ixfwrite cookies export \
  --provider auto \
  --output /tmp/ixunfei_profile_explorer_cookies.json
```

Treat cookie files and written content as sensitive. Do not print cookie values.

