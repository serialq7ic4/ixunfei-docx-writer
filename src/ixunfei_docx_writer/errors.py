from __future__ import annotations

import json
import sys
from typing import NoReturn


EXIT_CODES = {
    "bad_args": 2,
    "cookie_file_missing": 5,
    "cookie_export_failed": 6,
    "cookie_file_invalid": 7,
    "cookie_csrf_missing": 8,
    "remote_write_failed": 9,
    "update_check_failed": 10,
}


def fail(
    *,
    error_type: str,
    subtype: str,
    message: str,
    hint: str,
    retryable: bool = False,
) -> NoReturn:
    print(f"ERROR {message}", file=sys.stderr)
    if hint:
        print(f"HINT {hint}", file=sys.stderr)
    print(
        json.dumps(
            {
                "ok": False,
                "error": {
                    "type": error_type,
                    "subtype": subtype,
                    "message": message,
                    "hint": hint,
                    "retryable": retryable,
                },
            },
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        file=sys.stderr,
    )
    raise SystemExit(EXIT_CODES.get(subtype, 1))

