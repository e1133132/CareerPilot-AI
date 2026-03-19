from __future__ import annotations

from pathlib import Path


def load_resume_text(path: str) -> str:
    """
    Minimal resume loader for workshop use.
    Supports plain text files only (UTF-8 / system default fallback).
    """
    p = Path(path).expanduser()
    if not p.exists():
        raise FileNotFoundError(f"Resume file not found: {p}")
    if p.is_dir():
        raise IsADirectoryError(f"Resume path is a directory: {p}")

    try:
        return p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return p.read_text()

