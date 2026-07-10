import json

from ixunfei_docx_writer.cookies.common import cookie_diagnostics, write_cookie_json


def test_doctor_reports_cookie_metadata_without_values(tmp_path):
    output = tmp_path / "cookies.json"
    write_cookie_json(
        output,
        [
            {"name": "_csrf_token", "value": "secret-value", "domain": ".example.test"},
            {"name": "session", "value": "another-secret", "domain": ".example.test"},
        ],
    )

    payload = cookie_diagnostics(output)
    serialized = json.dumps(payload, ensure_ascii=False)

    assert payload["exists"] is True
    assert payload["cookieCount"] == 2
    assert payload["hasCsrf"] is True
    assert payload["cookieNames"] == ["_csrf_token", "session"]
    assert "secret-value" not in serialized
    assert "another-secret" not in serialized
