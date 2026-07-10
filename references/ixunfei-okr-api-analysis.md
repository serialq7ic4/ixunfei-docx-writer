# i讯飞/LarkShell OKR Maintenance Notes

This reference records the request shapes needed to maintain the OKR writer.
It intentionally uses generic hosts and identifiers.

## Authentication

OKR requests reuse the authenticated local desktop cookie jar. Mutation
requests also require the `lgw_csrf_token` cookie value in the
`x-lgw-csrf-token` header.

The writer refreshes this token immediately before authenticated OKR requests.
Cookie and token values must never be printed or committed.

## Read Requests

Load the selected OKR period:

```text
GET https://<tenant-host>/okrx/api/okr/owner/aggr_detail/?okr_id=<okr-id>
```

Load the current edit version:

```text
GET https://<tenant-host>/okrx/api/okr/<okr-id>/version/
```

Write verification always reads `aggr_detail` again and compares the visible
Objective/KR text with the requested content.

## Mutation Envelope

Mutation bodies use:

```json
{
  "draft_version": "<current version>",
  "conn_uuid": "<connection id>",
  "token": "<per-request mutation token>"
}
```

Delete requests send the same fields as query parameters. If the service asks
for a newer version, the writer refreshes it and retries.

## Objective Operations

Create:

```text
POST /okrx/api/draft_v2/objective/
```

The initial request creates an empty Objective. The returned Objective
identifier is then updated with:

```text
PUT /okrx/api/draft_v2/objective/<objective-id>/
```

Edit an existing published Objective:

```text
POST /okrx/api/draft_v2/enable/<objective-id>/
PUT  /okrx/api/draft_v2/objective/<objective-id>/
```

Publish:

```text
POST /okrx/api/draft_v2/publish/<objective-id>/
```

Publishing is scoped to an Objective identifier, not the parent OKR identifier.

Delete:

```text
POST   /okrx/api/draft_v2/enable/<objective-id>/
DELETE /okrx/api/draft_v2/objective/<objective-id>/
```

## KR Operations

Create:

```text
POST /okrx/api/draft_v2/kr/
PUT  /okrx/api/draft_v2/kr/<kr-id>/
```

Delete:

```text
DELETE /okrx/api/draft_v2/kr/<kr-id>/
```

When deleted KRs are part of an Objective update, their identifiers are also
included in the Objective publish request.

Order:

```text
POST /okrx/api/draft_v2/kr/pos/
```

## Editor Content

Objective and KR content uses a zoned delta document:

```json
{
  "0": {
    "ops": [{"insert": "text\n"}],
    "zoneId": "0",
    "zoneType": "Z"
  }
}
```

The `changesets` field is a JSON-encoded list of insert/delete statistics,
while `name` or `content` contains the JSON-encoded full delta document.

## Safety Invariants

- Mutation commands default to dry-run.
- `--objective-index` accepts exactly one Objective input.
- Indexed writes compare all non-target Objectives before and after mutation.
- `--prune` is required before unrelated content is deleted.
- Public output omits internal Objective and KR identifiers.
- Errors do not include cookies, CSRF values, mutation tokens, or raw remote
  payloads.
