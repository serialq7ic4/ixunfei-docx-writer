---
name: ixunfei-docx-writer
description: Use when publishing local Markdown into an authorized i讯飞/LarkShell docx document, or writing approved Objective and Key Result content into an i讯飞 OKR page.
---

# ixunfei-docx-writer

This skill is a thin wrapper around `ixfwrite`.

For Markdown publishing, run `ixfwrite docx publish` without `--apply` first,
inspect the JSON plan, and apply only after the requested title and content are
confirmed.

For OKR writing, place the approved Objective/KR text in a JSON file, run
`ixfwrite okr write` without `--apply`, inspect `actions`, and apply only after
the target is confirmed. Use `--objective-index N` for a specific Objective
slot. Use `--prune` only when deletion was explicitly requested.

If authentication is unavailable, run:

```bash
ixfwrite cookies export --provider auto \
  --output /tmp/ixunfei_profile_explorer_cookies.json
```

Never print cookie values.

