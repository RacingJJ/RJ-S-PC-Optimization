"""Reversible per-user registry changes with original-value backups."""
from __future__ import annotations

import json
import os
from pathlib import Path

BACKUP_DIR = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "RJ PC Optimizer"
BACKUP_FILE = BACKUP_DIR / "registry-backups.json"


def _winreg():
    if os.name != "nt":
        raise OSError("Windows registry optimizations are only available on Windows.")
    import winreg
    return winreg


def _read_value(action: dict[str, object]) -> dict[str, object]:
    winreg = _winreg()
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, str(action["path"]), 0, winreg.KEY_QUERY_VALUE) as key:
            value, value_type = winreg.QueryValueEx(key, str(action["name"]))
            return {"exists": True, "value": value, "type": int(value_type)}
    except FileNotFoundError:
        return {"exists": False, "value": None, "type": None}
    except OSError as error:
        if getattr(error, "winerror", None) in (2, 3):
            return {"exists": False, "value": None, "type": None}
        raise


def _write_value(action: dict[str, object], value: object) -> None:
    winreg = _winreg()
    value_type = winreg.REG_DWORD if action["type"] == "DWORD" else winreg.REG_SZ
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, str(action["path"]), 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, str(action["name"]), 0, value_type, value)


def _restore_value(action: dict[str, object], previous: dict[str, object]) -> None:
    winreg = _winreg()
    if previous.get("exists"):
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, str(action["path"]), 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, str(action["name"]), 0, int(previous["type"]), previous["value"])
        return
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, str(action["path"]), 0, winreg.KEY_SET_VALUE) as key:
            winreg.DeleteValue(key, str(action["name"]))
    except FileNotFoundError:
        pass
    except OSError as error:
        if getattr(error, "winerror", None) not in (2, 3):
            raise


def _load_backups() -> dict[str, object]:
    try:
        data = json.loads(BACKUP_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _save_backups(backups: dict[str, object]) -> None:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    temporary = BACKUP_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(backups, indent=2), encoding="utf-8")
    temporary.replace(BACKUP_FILE)


def is_applied(tweak: dict[str, object]) -> bool:
    try:
        for action in tweak["actions"]:
            current = _read_value(action)
            if not current["exists"] or current["value"] != action["value"]:
                return False
        return True
    except OSError:
        return False


def apply_tweak(tweak: dict[str, object]) -> None:
    actions = list(tweak["actions"])
    backups = _load_backups()
    saved = backups.get(str(tweak["id"]))
    has_valid_backup = isinstance(saved, list) and len(saved) == len(actions)
    originals = saved if has_valid_backup else [_read_value(action) for action in actions]
    if not has_valid_backup:
        backups[str(tweak["id"])] = originals
        _save_backups(backups)

    changed: list[int] = []
    try:
        for index, action in enumerate(actions):
            _write_value(action, action["value"])
            changed.append(index)
    except Exception:
        for index in reversed(changed):
            _restore_value(actions[index], originals[index])
        if not has_valid_backup:
            backups.pop(str(tweak["id"]), None)
            _save_backups(backups)
        raise


def undo_tweak(tweak: dict[str, object]) -> None:
    backups = _load_backups()
    key = str(tweak["id"])
    originals = backups.get(key)
    actions = list(tweak["actions"])
    if not isinstance(originals, list) or len(originals) != len(actions):
        raise ValueError("No saved original setting was found. This switch can only be undone after RJ PC Optimizer has applied it.")
    restored: list[int] = []
    try:
        for index in reversed(range(len(actions))):
            _restore_value(actions[index], originals[index])
            restored.append(index)
    except Exception:
        for index in reversed(restored):
            _write_value(actions[index], actions[index]["value"])
        raise
    backups.pop(key, None)
    _save_backups(backups)
