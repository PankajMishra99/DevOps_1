import os
import time
from datetime import datetime, timezone

import psutil

from .config import get_disk_path

_started_at = time.time()


def get_cpu_metrics():
    frequency = psutil.cpu_freq()
    return {
        "usage_percent": psutil.cpu_percent(interval=0.1),
        "logical_cores": psutil.cpu_count(logical=True),
        "physical_cores": psutil.cpu_count(logical=False),
        "frequency_mhz": round(frequency.current, 2) if frequency else None,
    }


def get_memory_metrics():
    memory = psutil.virtual_memory()
    return {
        "total_bytes": memory.total,
        "available_bytes": memory.available,
        "used_bytes": memory.used,
        "usage_percent": memory.percent,
    }


def get_disk_metrics():
    path = get_disk_path()
    disk = psutil.disk_usage(path)
    return {
        "path": os.path.abspath(path),
        "total_bytes": disk.total,
        "used_bytes": disk.used,
        "free_bytes": disk.free,
        "usage_percent": disk.percent,
    }


def get_system_overview():
    return {
        "recorded_at": datetime.now(timezone.utc),
        "application_status": "healthy",
        "api_status": "healthy",
        "system_uptime_seconds": round(max(0, time.time() - psutil.boot_time()), 2),
        "application_uptime_seconds": round(max(0, time.time() - _started_at), 2),
        "cpu": get_cpu_metrics(),
        "memory": get_memory_metrics(),
        "disk": get_disk_metrics(),
    }
