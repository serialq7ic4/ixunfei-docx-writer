import json

import pytest

from ixunfei_docx_writer import cli, errors


def test_version_prints_package_version(capsys):
    assert cli.main(["--version"]) == 0
    assert capsys.readouterr().out.strip() == "ixfwrite 0.1.0"


def test_parser_exposes_required_command_groups():
    parser = cli.build_parser()
    help_text = parser.format_help()

    for command in ("docx", "okr", "cookies", "doctor", "setup", "update"):
        assert command in help_text


def test_fail_prints_machine_readable_error(capsys):
    with pytest.raises(SystemExit) as exc:
        errors.fail(
            error_type="usage",
            subtype="bad_args",
            message="missing input",
            hint="pass a file",
        )

    assert exc.value.code == 2
    stderr = capsys.readouterr().err
    payload = json.loads(stderr.strip().splitlines()[-1])
    assert payload["error"]["subtype"] == "bad_args"
    assert payload["error"]["hint"] == "pass a file"
