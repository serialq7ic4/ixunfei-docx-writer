from __future__ import annotations

import argparse

from ixunfei_docx_writer import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ixfwrite")
    parser.add_argument("--version", action="store_true", help="Show version and exit.")
    commands = parser.add_subparsers(dest="command")

    docx = commands.add_parser("docx", help="Publish Markdown as a docx document.")
    docx.add_subparsers(dest="docx_command")

    okr = commands.add_parser("okr", help="Write approved OKR content.")
    okr.add_subparsers(dest="okr_command")

    cookies = commands.add_parser("cookies", help="Manage local session cookies.")
    cookies.add_subparsers(dest="cookies_command")

    commands.add_parser("doctor", help="Inspect local writer prerequisites.")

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
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
