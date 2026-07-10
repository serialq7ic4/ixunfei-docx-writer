from pathlib import Path
import tomllib

from ixunfei_docx_writer.setup import install_skill_wrappers, normalize_runtimes


ROOT = Path(__file__).resolve().parents[1]


def test_normalize_runtimes_supports_auto_and_aliases():
    assert normalize_runtimes(["auto"]) == ["codex", "claude-code"]
    assert normalize_runtimes(["codex", "claude"]) == ["codex", "claude-code"]
    assert normalize_runtimes(["claude-code"]) == ["claude-code"]
    assert normalize_runtimes(["none"]) == []


def test_dev_extra_includes_cryptography_for_cookie_provider_tests():
    pyproject = tomllib.loads(
        (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    )

    assert "cryptography>=42.0" in pyproject["project"]["optional-dependencies"][
        "dev"
    ]


def test_install_skill_wrapper_uses_renamed_destination(tmp_path):
    result = install_skill_wrappers(
        project_root=ROOT,
        home=tmp_path,
        runtimes=["codex"],
        force=False,
        env={},
    )

    destination = tmp_path / ".codex" / "skills" / "ixunfei-docx-writer"
    assert result["installed"] == [
        {"runtime": "codex", "path": str(destination)}
    ]
    skill_text = (destination / "SKILL.md").read_text(encoding="utf-8")
    assert "name: ixunfei-docx-writer" in skill_text
    assert "ixunfei-docx-publisher" not in skill_text


def test_install_skill_wrapper_does_not_overwrite_without_force(tmp_path):
    destination = tmp_path / ".codex" / "skills" / "ixunfei-docx-writer"
    destination.mkdir(parents=True)
    (destination / "marker.txt").write_text("keep", encoding="utf-8")

    result = install_skill_wrappers(
        project_root=ROOT,
        home=tmp_path,
        runtimes=["codex"],
        force=False,
        env={},
    )

    assert result["installed"] == []
    assert result["skipped"][0]["reason"] == "exists"
    assert (destination / "marker.txt").read_text(encoding="utf-8") == "keep"
