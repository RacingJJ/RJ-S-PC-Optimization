"""Preview-only cleanup discovery. No files are deleted by this module."""
from __future__ import annotations

import os
import tempfile
import time
from pathlib import Path


def find_cleanup_candidates(min_age_days: int = 7, cancel_event=None) -> dict[str, object]:
    temp_root = Path(tempfile.gettempdir())
    cutoff = time.time() - max(0, min_age_days) * 86400
    candidates: list[dict[str, object]] = []
    total_bytes = 0

    if not temp_root.is_dir():
        return {"root": str(temp_root), "files": candidates, "total_bytes": 0, "skipped": 0}

    skipped = 0
    for current, dirs, filenames in os.walk(temp_root, topdown=True, onerror=lambda _error: None):
        if cancel_event is not None and cancel_event.is_set():
            break
        for filename in filenames:
            if cancel_event is not None and cancel_event.is_set():
                break
            path = Path(current) / filename
            try:
                stat = path.stat()
                if not path.is_file() or stat.st_mtime > cutoff:
                    continue
                size = stat.st_size
                candidates.append({"path": str(path), "name": filename, "size": size})
                total_bytes += size
            except (PermissionError, FileNotFoundError, OSError):
                skipped += 1

    candidates.sort(key=lambda item: int(item["size"]), reverse=True)
    return {"root": str(temp_root), "files": candidates, "total_bytes": total_bytes, "skipped": skipped}
