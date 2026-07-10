from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from ixunfei_docx_writer import __version__
from ixunfei_docx_writer.cookies import DEFAULT_COOKIES, export_cookie_session
from ixunfei_docx_writer.cookies.common import cookie_diagnostics
from ixunfei_docx_writer.cookies.macos_larkshell import (
    DEFAULT_APP_SUPPORT,
    DEFAULT_HOST_LIKE,
    DEFAULT_KEYCHAIN_SERVICE,
)
from ixunfei_docx_writer.docx import DEFAULT_SPACE_API, DocxPublishConfig, publish_markdown
from ixunfei_docx_writer.errors import fail
from ixunfei_docx_writer.okr import OkrWriteConfig, write_okr
from ixunfei_docx_writer.setup import install_skill_wrappers, packaged_project_root
from ixunfei_docx_writer.update import (
    DEFAULT_RELEASE_REPO,
    check_latest_release,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ixfwrite")
    parser.add_argument("--version", action="store_true", help="Show version and exit.")
    commands = parser.add_subparsers(dest="command")

    docx = commands.add_parser("docx", help="Publish Markdown as a docx document.")
    docx_commands = docx.add_subparsers(dest="docx_command")
    publish = docx_commands.add_parser("publish", help="Publish a Markdown file.")
    publish.add_argument("markdown")
    publish.add_argument("--base-url", required=True)
    publish.add_argument("--space-api", default=DEFAULT_SPACE_API)
    publish.add_argument("--cookies", default=DEFAULT_COOKIES)
    publish.add_argument("--member-id", default="")
    publish.add_argument("--parent-token", default="")
    publish.add_argument("--title", default="")
    publish.add_argument("--title-suffix", default="")
    publish.add_argument("--require", action="append", default=[])
    publish.add_argument("--apply", action="store_true")
    publish.add_argument("--dry-run", action="store_true")

    okr = commands.add_parser("okr", help="Write approved OKR content.")
    okr_commands = okr.add_subparsers(dest="okr_command")
    okr_write = okr_commands.add_parser("write", help="Write Objective and KR content.")
    okr_write.add_argument("--url", required=True)
    okr_write.add_argument("--input", required=True)
    okr_write.add_argument("--cookies", default=DEFAULT_COOKIES)
    okr_write.add_argument("--base-url", default="")
    okr_write.add_argument("--objective-index", type=int)
    okr_write.add_argument("--prune", action="store_true")
    okr_write.add_argument("--apply", action="store_true")
    okr_write.add_argument("--dry-run", action="store_true")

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
    setup_commands = setup.add_subparsers(dest="setup_command")
    setup_skills = setup_commands.add_parser(
        "skills",
        help="Install Codex and Claude Code skill wrappers.",
    )
    setup_skills.add_argument("--runtimes", default="auto")
    setup_skills.add_argument("--force", action="store_true")
    setup_skills.add_argument("--json", action="store_true", dest="as_json")

    update = commands.add_parser("update", help="Check releases and refresh skills.")
    update_commands = update.add_subparsers(dest="update_command")
    update_check = update_commands.add_parser(
        "check",
        help="Check the latest GitHub Release.",
    )
    update_check.add_argument("--repo", default=DEFAULT_RELEASE_REPO)
    update_check.add_argument("--json", action="store_true", dest="as_json")
    update_skills = update_commands.add_parser(
        "skills",
        help="Refresh installed skill wrappers.",
    )
    update_skills.add_argument("--runtimes", default="auto")
    update_skills.add_argument("--json", action="store_true", dest="as_json")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.version:
        print(f"ixfwrite {__version__}")
        return 0
    if args.command == "docx" and args.docx_command == "publish":
        try:
            payload = publish_markdown(
                DocxPublishConfig(
                    markdown_path=Path(args.markdown),
                    base_url=args.base_url,
                    cookies_path=Path(args.cookies),
                    space_api=args.space_api,
                    member_id=args.member_id,
                    parent_token=args.parent_token,
                    title=args.title,
                    title_suffix=args.title_suffix,
                    required_text=tuple(args.require),
                    apply=bool(args.apply and not args.dry_run),
                )
            )
        except Exception as exc:
            fail(
                error_type="remote",
                subtype="remote_write_failed",
                message=str(exc),
                hint="Check the Markdown path, tenant URL, local session, and document permissions.",
                retryable=True,
            )
        print(json.dumps(payload, ensure_ascii=False))
        return 0
    if args.command == "okr" and args.okr_command == "write":
        try:
            payload = write_okr(
                OkrWriteConfig(
                    url=args.url,
                    input_path=Path(args.input),
                    cookies_path=Path(args.cookies),
                    base_url=args.base_url,
                    objective_index=args.objective_index,
                    prune=args.prune,
                    apply=bool(args.apply and not args.dry_run),
                )
            )
        except Exception as exc:
            fail(
                error_type="remote",
                subtype="remote_write_failed",
                message=str(exc),
                hint="Check the OKR URL, input JSON, local session, and edit permissions.",
                retryable=True,
            )
        print(json.dumps(payload, ensure_ascii=False))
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
    if args.command == "setup" and args.setup_command == "skills":
        try:
            payload = install_skill_wrappers(
                packaged_project_root(),
                Path.home(),
                args.runtimes.split(","),
                args.force,
                dict(os.environ),
            )
        except ValueError as exc:
            fail(
                error_type="usage",
                subtype="bad_args",
                message=str(exc),
                hint="Use auto, all, none, codex, claude-code, or a comma-separated list.",
            )
        if args.as_json:
            print(json.dumps(payload, ensure_ascii=False))
        else:
            print(f"installed {len(payload['installed'])} wrapper(s)")
        return 0
    if args.command == "update" and args.update_command == "check":
        try:
            payload = check_latest_release(
                repo=args.repo,
                current_version=__version__,
            )
        except Exception as exc:
            fail(
                error_type="remote",
                subtype="update_check_failed",
                message=str(exc),
                hint="Check network access and the GitHub repository name.",
                retryable=True,
            )
        if args.as_json:
            print(json.dumps(payload, ensure_ascii=False))
        else:
            print(f"current {payload['currentVersion']}")
            print(f"latest {payload['latestVersion']}")
            print(
                f"updateAvailable {str(payload['updateAvailable']).lower()}"
            )
            if payload["installCommand"]:
                print(payload["installCommand"])
        return 0
    if args.command == "update" and args.update_command == "skills":
        try:
            payload = install_skill_wrappers(
                packaged_project_root(),
                Path.home(),
                args.runtimes.split(","),
                True,
                dict(os.environ),
            )
        except ValueError as exc:
            fail(
                error_type="usage",
                subtype="bad_args",
                message=str(exc),
                hint="Use auto, all, none, codex, claude-code, or a comma-separated list.",
            )
        payload = {**payload, "updated": True}
        if args.as_json:
            print(json.dumps(payload, ensure_ascii=False))
        else:
            print(f"updated {len(payload['installed'])} wrapper(s)")
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
