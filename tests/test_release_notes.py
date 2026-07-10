import pytest

from ixunfei_docx_writer.release_notes import extract_version_section


def test_extracts_exact_version_section():
    markdown = (
        "# Changelog\n\n"
        "## v0.1.0 - 2026-07-10\n\n"
        "### Added\n\n"
        "- First release.\n\n"
        "## v0.0.1\n"
    )

    assert extract_version_section(markdown, "0.1.0") == (
        "### Added\n\n- First release."
    )


def test_missing_version_fails():
    with pytest.raises(ValueError, match="version section not found"):
        extract_version_section("# Changelog\n", "0.1.0")
