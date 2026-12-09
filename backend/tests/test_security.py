"""Security unit tests for redaction, path traversal jailing, and key hashing."""

from pathlib import Path

import pytest

from app.security.keys import generate_project_api_key, verify_api_key
from app.security.path_jail import read_safe_code_snippet, resolve_safe_project_file, validate_workspace_path
from app.security.redactor import REDACTED, redact_text, redact_value


def test_secret_redaction_text_and_nested_dict() -> None:
    raw = "Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.secret.sig postgresql://admin:superpass@localhost:5432/db"
    cleaned, hits = redact_text(raw)
    assert "superpass" not in cleaned
    assert "eyJhbGciOiJIUzI1NiJ9" not in cleaned
    assert REDACTED in cleaned
    assert hits >= 2

    nested, nested_hits = redact_value(
        {
            "api_key": "sk-1234567890abcdef1234",
            "nested": {"note": "ghp_1234567890abcdefghij123456"},
            "safe": "ok",
        }
    )
    assert nested["api_key"] == REDACTED
    assert REDACTED in nested["nested"]["note"]
    assert nested["safe"] == "ok"
    assert nested_hits >= 2


def test_path_jail_blocks_traversal_and_sensitive_files(tmp_path: Path) -> None:
    workspace = tmp_path / "repo"
    workspace.mkdir()
    (workspace / "app.py").write_text("line1\nline2\nraise RuntimeError('boom')\nline4\n", encoding="utf-8")
    (workspace / ".env").write_text("SECRET=123\n", encoding="utf-8")
    outside = tmp_path / "outside.py"
    outside.write_text("secret = 42\n", encoding="utf-8")

    assert resolve_safe_project_file(workspace, "../outside.py") is None
    assert resolve_safe_project_file(workspace, str(outside)) is None
    assert resolve_safe_project_file(workspace, ".env") is None
    assert resolve_safe_project_file(workspace, "app.py\x00.txt") is None

    result = read_safe_code_snippet(workspace, "app.py", target_line=3, context_lines=1)
    assert result is not None
    rel_path, lines = result
    assert rel_path == "app.py"
    assert [entry["line"] for entry in lines] == [2, 3, 4]
    assert lines[1]["is_target"] is True


def test_validate_workspace_blocks_nonexistent_and_system_dirs(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        validate_workspace_path(str(tmp_path / "does_not_exist"))
    with pytest.raises(ValueError):
        validate_workspace_path("C:/Windows")


def test_api_key_generation_and_verification() -> None:
    plaintext, prefix, digest = generate_project_api_key()
    assert plaintext.startswith("causal_proj_")
    assert plaintext.startswith(prefix)
    assert verify_api_key(plaintext, digest) is True
    assert verify_api_key("causal_proj_wrong_key", digest) is False
