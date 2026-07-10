import base64
import json
import os
import sqlite3
import stat
import subprocess

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from ixunfei_docx_writer.cookies.common import load_cookie_objects, write_cookie_json
from ixunfei_docx_writer.cookies.macos_larkshell import find_keychain_password
from ixunfei_docx_writer.cookies.windows_larkshell import (
    decrypt_chromium_cookie_value,
    export_cookies_from_db,
    find_cookie_db,
    unwrap_local_state_key,
)


def assert_private_posix_mode(path):
    if os.name != "nt":
        assert stat.S_IMODE(path.stat().st_mode) == 0o600


def test_macos_keychain_lookup_does_not_require_account(monkeypatch):
    calls = []

    def fake_check_output(command, **_kwargs):
        calls.append(command)
        return "secret\n"

    monkeypatch.setattr(subprocess, "check_output", fake_check_output)

    assert find_keychain_password("Suite App Safe Storage") == "secret"
    assert "-a" not in calls[0]


def test_macos_keychain_lookup_accepts_explicit_account(monkeypatch):
    calls = []

    def fake_check_output(command, **_kwargs):
        calls.append(command)
        return "secret\n"

    monkeypatch.setattr(subprocess, "check_output", fake_check_output)

    assert find_keychain_password("Suite App Safe Storage", "example-account") == "secret"
    assert calls[0][-2:] == ["-a", "example-account"]


def test_exported_cookie_file_is_private(tmp_path):
    output = tmp_path / "cookies.json"

    write_cookie_json(
        output,
        [{"name": "_csrf_token", "value": "secret-value", "domain": ".example.test"}],
    )

    assert_private_posix_mode(output)
    assert load_cookie_objects(output)[0]["name"] == "_csrf_token"


def test_windows_cookie_db_accepts_explicit_path(tmp_path):
    db = tmp_path / "Cookies"
    db.write_bytes(b"sqlite")

    assert find_cookie_db(cookies_db=db, app_data=None) == db


def test_windows_local_state_key_strips_dpapi_prefix():
    wrapped = b"wrapped-key"
    encrypted_key = base64.b64encode(b"DPAPI" + wrapped).decode("ascii")

    key = unwrap_local_state_key(encrypted_key, dpapi_unprotect=lambda value: b"k" * 32)

    assert key == b"k" * 32


def test_windows_chromium_cookie_decrypts_aes_gcm():
    master_key = b"k" * 32
    nonce = b"n" * 12
    encrypted = AESGCM(master_key).encrypt(nonce, b"synthetic-csrf", None)

    value = decrypt_chromium_cookie_value(b"v10" + nonce + encrypted, master_key)

    assert value == "synthetic-csrf"


def test_windows_export_writes_browser_cookie_json(tmp_path):
    db = tmp_path / "Cookies"
    conn = sqlite3.connect(db)
    conn.execute(
        """
        CREATE TABLE cookies (
            host_key TEXT,
            name TEXT,
            value TEXT,
            encrypted_value BLOB,
            path TEXT,
            is_secure INTEGER
        )
        """
    )
    conn.execute(
        "INSERT INTO cookies VALUES (?, ?, ?, ?, ?, ?)",
        (".example.test", "_csrf_token", "", b"encrypted", "/", 1),
    )
    conn.commit()
    conn.close()
    output = tmp_path / "cookies.json"

    payload = export_cookies_from_db(
        db,
        output,
        "%.example.test",
        decrypt_value=lambda value: "csrf",
    )

    assert payload["cookieCount"] == 1
    assert payload["hasCsrf"] is True
    assert json.loads(output.read_text(encoding="utf-8"))[0]["value"] == "csrf"
    assert_private_posix_mode(output)
