# i讯飞/LarkShell Docx API Notes

These maintenance notes describe the authenticated web requests used by the
writer. They are not the public Feishu OpenAPI and require the user's active
local desktop session.

## Authentication

The cookie jar must contain a non-empty `_csrf_token`. The writer copies it to
the `X-CSRFToken` header and sends the original authenticated cookies.

Cookie files are secrets. Never commit their values or include them in logs,
issues, documentation, or release artifacts.

## Endpoints

Create a document:

```text
POST https://internal-api-space.xfchat.iflytek.com/space/api/explorer/v2/create/object/
```

Form fields:

```text
type=22
source=0
uuid=<uuid>
name=<document title>
parent_token=<optional folder token>
```

Read document client data:

```text
GET https://internal-api-space.xfchat.iflytek.com/space/api/docx/pages/client_vars?id=<doc_token>&open_type=1
```

Write block changes:

```text
POST https://<tenant-host>/space/api/docx/blocks/user_change
```

Request shape:

```json
{
  "member_id": "<authenticated author id>",
  "uuid": "<uuid>",
  "page_id": "<doc token>",
  "change_map": {}
}
```

The writer reads the authenticated author identifier from the newly created
document root block. `--member-id` exists only as an explicit diagnostic
override.

## Block IDs

Accepted generated block IDs use:

```text
doxrz + 22 random alphanumeric characters
```

## Text Attribs

Single-line attributed text:

```text
*0+<base36 character count>
```

Multi-line text containing `N` newline characters:

```text
*0|<base36 N>+<base36 chars through last newline>*0+<base36 remaining chars>
```

The `apool` author tuple must match the authenticated document author.

## Supported Blocks

Reliable blocks:

- `text`
- `heading1` through `heading9`
- `bullet`
- `ordered`
- `code`
- `quote_container` with a child `text` block
- `callout` with child blocks and non-empty emoji fields

Code blocks require a caption object even when the caption is empty. Callouts
require both `emoji_id` and `emoji_value`.

Sheet, flowchart, whiteboard, and diagram blocks require separately created
resource tokens. Markdown tables are rendered as readable callout timelines
until a supported sheet resource workflow is available.
