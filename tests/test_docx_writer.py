from pathlib import Path

import pytest

from ixunfei_docx_writer import cli
from ixunfei_docx_writer.docx import (
    BlockFactory,
    DocxPublishConfig,
    attrib_for,
    build_blocks,
    parse_markdown,
    publish_markdown,
    resolve_member_id,
)


FIXTURE = Path(__file__).parent / "fixtures" / "sample.md"


def test_parse_markdown_builds_supported_block_types():
    title, specs = parse_markdown(FIXTURE.read_text(encoding="utf-8"))

    assert title == "Writer Sample"
    assert [spec[0] for spec in specs] == [
        "text",
        "heading2",
        "bullet",
        "ordered",
        "code",
        "callout",
        "quote",
        "callout",
    ]
    code = next(spec for spec in specs if spec[0] == "code")
    assert code[1] == "echo one\necho two"


def test_markdown_requires_level_one_title():
    with pytest.raises(ValueError, match="level-1 title"):
        parse_markdown("paragraph only")


def test_multiline_attrib_preserves_line_count():
    assert attrib_for("one\ntwo") == "*0|1+4*0+3"


def test_build_blocks_keeps_multiline_code_as_one_block():
    _, specs = parse_markdown(FIXTURE.read_text(encoding="utf-8"))
    top_ids, entries = build_blocks(specs, "page-1", BlockFactory("author-1"))
    blocks = dict(entries)
    code_ids = [block_id for block_id in top_ids if blocks[block_id]["type"] == "code"]

    assert len(code_ids) == 1
    code_text = blocks[code_ids[0]]["text"]["initialAttributedTexts"]["text"]["0"]
    assert code_text == "echo one\necho two"


def test_member_id_defaults_to_authenticated_root_author():
    root = {"data": {"author": "author-1"}}

    assert resolve_member_id("", root) == "author-1"
    assert resolve_member_id("override-1", root) == "override-1"


def test_publish_markdown_dry_run_does_not_require_cookie_file(tmp_path):
    markdown = tmp_path / "note.md"
    markdown.write_text("# Dry Run\n\nBody.", encoding="utf-8")

    result = publish_markdown(
        DocxPublishConfig(
            markdown_path=markdown,
            base_url="https://tenant.example.test",
            apply=False,
        )
    )

    assert result["ok"] is True
    assert result["dryRun"] is True
    assert result["title"] == "Dry Run"
    assert result["counts"] == {"text": 1}


def test_docx_cli_requires_tenant_base_url():
    parser = cli.build_parser()

    with pytest.raises(SystemExit):
        parser.parse_args(["docx", "publish", str(FIXTURE)])

    args = parser.parse_args(
        [
            "docx",
            "publish",
            str(FIXTURE),
            "--base-url",
            "https://tenant.example.test",
        ]
    )
    assert args.base_url == "https://tenant.example.test"
