"""Background-friendly storage scanning helpers. These functions never modify files."""
from __future__ import annotations

import os
from pathlib import Path

SKIP_DIR_NAMES = {
    "$recycle.bin", "system volume information", "windows", "program files",
    "program files (x86)", "programdata", "appdata",
}


def scan_largest_files(root: str | Path, limit: int = 100, cancel_event=None) -> list[dict[str, object]]:
    root_path = Path(root)
    found: list[dict[str, object]] = []
    if not root_path.exists() or not root_path.is_dir():
        return found

    for current, dirs, filenames in os.walk(root_path, topdown=True, onerror=lambda _error: None):
        if cancel_event is not None and cancel_event.is_set():
            break
        dirs[:] = [name for name in dirs if name.lower() not in SKIP_DIR_NAMES]
        for filename in filenames:
            if cancel_event is not None and cancel_event.is_set():
                break
            path = Path(current) / filename
            try:
                size = path.stat().st_size
            except (PermissionError, FileNotFoundError, OSError):
                continue
            found.append({"path": str(path), "name": filename, "size": size})

    found.sort(key=lambda item: int(item["size"]), reverse=True)
    return found[:max(1, limit)]


def format_bytes(value: int) -> str:
    amount = float(value)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if amount < 1024 or unit == "TB":
            return f"{amount:.1f} {unit}" if unit != "B" else f"{int(amount)} B"
        amount /= 1024
    return f"{amount:.1f} TB"
