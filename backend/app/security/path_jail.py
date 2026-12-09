"""Path traversal prevention and safe local source-code snippet retrieval."""

from pathlib import Path

_FORBIDDEN_FILENAMES = {
    ".env",
    ".env.local",
    ".env.production",
    ".env.development",
    "id_rsa",
    "id_ed25519",
}

_FORBIDDEN_SUFFIXES = (".pem", ".key", ".pfx", ".p12", ".db", ".sqlite", ".sqlite3")

_SYSTEM_ROOTS = (
    Path("C:/Windows").resolve(),
    Path("C:/Program Files").resolve(),
    Path("C:/Program Files (x86)").resolve(),
)


def validate_workspace_path(raw_path: str) -> Path:
    """Validate that a user-supplied workspace root exists and is not a protected system dir."""
    candidate = Path(raw_path).expanduser().resolve()
    if not candidate.exists() or not candidate.is_dir():
        raise ValueError(f"Workspace path does not exist or is not a directory: {raw_path}")
    for sys_root in _SYSTEM_ROOTS:
        if candidate == sys_root or candidate.is_relative_to(sys_root):
            raise ValueError("Refusing to register protected system directory as workspace.")
    if str(candidate) in ("/", "C:\\", "C:/"):
        raise ValueError("Refusing to register filesystem root as workspace.")
    return candidate


def resolve_safe_project_file(workspace_root: str | Path, file_ref: str) -> Path | None:
    """Resolve a stack-trace or relative file path strictly inside workspace_root."""
    if not workspace_root or not file_ref:
        return None
    if "\x00" in file_ref:
        return None

    root = Path(workspace_root).resolve()
    raw = Path(file_ref)

    # Try direct resolution if absolute, otherwise resolve relative to workspace root
    candidates: list[Path] = []
    if raw.is_absolute():
        candidates.append(raw.resolve())
    else:
        candidates.append((root / raw).resolve())

    # Fallback: match trailing relative subpath if stack trace came from another directory root
    parts = [p for p in raw.parts if p not in ("/", "\\", "..", ".") and ":" not in p]
    for idx in range(len(parts)):
        sub = Path(*parts[idx:])
        candidates.append((root / sub).resolve())

    for resolved in candidates:
        if not resolved.is_relative_to(root):
            continue
        if not resolved.exists() or not resolved.is_file():
            continue
        name_lower = resolved.name.lower()
        if name_lower in _FORBIDDEN_FILENAMES or name_lower.startswith(".env."):
            continue
        if resolved.suffix.lower() in _FORBIDDEN_SUFFIXES:
            continue
        if ".git" in resolved.parts:
            continue
        return resolved

    return None


def read_safe_code_snippet(
    workspace_root: str | Path,
    file_ref: str,
    target_line: int,
    context_lines: int = 4,
) -> tuple[str, list[dict[str, object]]] | None:
    """Return relative file path and numbered lines around target_line inside workspace_root."""
    safe_path = resolve_safe_project_file(workspace_root, file_ref)
    if safe_path is None:
        return None

    root = Path(workspace_root).resolve()
    try:
        content = safe_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return None

    if not content:
        return safe_path.relative_to(root).as_posix(), []

    line_num = max(1, min(target_line or 1, len(content)))
    start = max(1, line_num - context_lines)
    end = min(len(content), line_num + context_lines)
    snippet = [
        {
            "line": idx,
            "code": content[idx - 1],
            "is_target": idx == line_num,
        }
        for idx in range(start, end + 1)
    ]
    return safe_path.relative_to(root).as_posix(), snippet
