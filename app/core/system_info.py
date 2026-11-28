"""Read-only Windows and cross-platform system metrics for the dashboard."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import platform

import psutil


@dataclass(frozen=True)
class SystemMetrics:
    cpu_percent: float
    memory_percent: float
    memory_used_gb: float
    memory_total_gb: float
    platform_name: str
    processor: str
    drives: list[dict[str, object]]


def _gb(value: int) -> float:
    return round(value / (1024 ** 3), 1)


def get_system_metrics() -> SystemMetrics:
    memory = psutil.virtual_memory()
    drives: list[dict[str, object]] = []
    seen: set[str] = set()

    for partition in psutil.disk_partitions(all=False):
        mount = partition.mountpoint
        if mount in seen:
            continue
        seen.add(mount)
        try:
            usage = psutil.disk_usage(mount)
        except (PermissionError, OSError):
            continue
        drives.append({
            "mount": mount,
            "used_gb": _gb(usage.used),
            "total_gb": _gb(usage.total),
            "percent": usage.percent,
            "free_gb": _gb(usage.free),
        })

    return SystemMetrics(
        cpu_percent=psutil.cpu_percent(interval=None),
        memory_percent=memory.percent,
        memory_used_gb=_gb(memory.used),
        memory_total_gb=_gb(memory.total),
        platform_name=f"{platform.system()} {platform.release()}",
        processor=platform.processor() or "Processor information unavailable",
        drives=drives,
    )
