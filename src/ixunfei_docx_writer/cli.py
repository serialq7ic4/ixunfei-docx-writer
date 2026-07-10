from __future__ import annotations

import argparse
import json
from pathlib import Path

from ixunfei_docx_writer import __version__
from ixunfei_docx_writer.cookies import DEFAULT_COOKIES, export_cookie_session
from ixunfei_docx_writer.cookies.common import cookie_diagnostics
from ixunfei_docx_writer.cookies.macos_larkshell import (
    DEFAULT_APP_SUPPORT,
    DEFAULT_HOST_LIKE,
    DEFAULT_KEYCHAIN_SERVICE,
)
from ixunfei_docx_writer.errors import fail


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ixfwrite")
    parser.add_argument("--version", action="store_true", help="Show version and exit.")
    commands = parser.add_subparsers(dest="command")

    docx = commands.add_parser("docx", help="Publish Markdown as a docx document.")
    docx.add_subparsers(dest="docx_command")

    okr = commands.add_parser("okr", help="Write approved OKR content.")
    okr.add_subparsers(dest="okr_command")

    cookies = commands.add_parser("cookies", help="Manage local session cookies.")
    cookie_commands = cookies.add_subparsers(dest="cookies_command")
    export = cookie_commands.add_parser("export", help="Export local LarkShell cookies.")
    export.add_argument(
        "--provider",
        default="auto",
        choices=["auto", "macos-larkshell", "windows-larkshell"],
    )
    export.add_argument("--output", default=DEFAULT_COOKIES)
    export.add_argument("--app-support", default=DEFAULT_APP_SUPPORT)
    export.add_argument("--cookies-db", default="")
    export.add_argument("--host-like", default=DEFAULT_HOST_LIKE)
    export.add_argument("--keychain-service", default=DEFAULT_KEYCHAIN_SERVICE)
    export.add_argument("--keychain-account", default="")
    export.add_argument("--app-data", default="")
    export.add_argument("--local-state", default="")

    doctor = commands.add_parser("doctor", help="Inspect local writer prerequisites.")
    doctor.add_argument("--cookies", default=DEFAULT_COOKIES)
    doctor.add_argument("--json", action="store_true", dest="as_json")

    setup = commands.add_parser("setup", help="Install local agent integrations.")
    setup.add_subparsers(dest="setup_command")

    update = commands.add_parser("update", help="Check releases and refresh skills.")
    update.add_subparsers(dest="update_command")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.version:
        print(f"ixfwrite {__version__}")
        return 0
    if args.command == "cookies" and args.cookies_command == "export":
        try:
            payload = export_cookie_session(
                provider=args.provider,
                output=Path(args.output),
                app_support=Path(args.app_support),
                cookies_db=Path(args.cookies_db) if args.cookies_db else None,
                host_like=args.host_like,
                keychain_service=args.keychain_service,
                keychain_account=args.keychain_account,
                app_data=Path(args.app_data) if args.app_data else None,
                local_state=Path(args.local_state) if args.local_state else None,
            )
        except Exception as exc:
            fail(
                error_type="cookie",
                subtype="cookie_export_failed",
                message=str(exc),
                hint="Confirm the desktop client is logged in and retry cookie export.",
            )
        print(json.dumps(payload, ensure_ascii=False))
        return 0
    if args.command == "doctor":
        try:
            payload = cookie_diagnostics(Path(args.cookies))
        except Exception as exc:
            fail(
                error_type="cookie",
                subtype="cookie_file_invalid",
                message=str(exc),
                hint="Export a fresh local session or pass a valid cookie file.",
            )
        if args.as_json:
            print(json.dumps(payload, ensure_ascii=False))
        else:
            for key, value in payload.items():
                print(f"{key} {value}")
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
