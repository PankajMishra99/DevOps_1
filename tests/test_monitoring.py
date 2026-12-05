from types import SimpleNamespace
from unittest.mock import patch

from backend.app.monitoring import get_cpu_metrics, get_disk_metrics, get_memory_metrics


def test_cpu_metrics_include_usage_and_core_counts():
    with (
        patch("backend.app.monitoring.psutil.cpu_percent", return_value=21.5),
        patch("backend.app.monitoring.psutil.cpu_count", side_effect=[8, 4]),
        patch("backend.app.monitoring.psutil.cpu_freq", return_value=SimpleNamespace(current=2400.0)),
    ):
        metrics = get_cpu_metrics()

    assert metrics == {
        "usage_percent": 21.5,
        "logical_cores": 8,
        "physical_cores": 4,
        "frequency_mhz": 2400.0,
    }


def test_memory_metrics_include_byte_counts_and_percentage():
    memory = SimpleNamespace(total=1000, available=600, used=400, percent=40.0)
    with patch("backend.app.monitoring.psutil.virtual_memory", return_value=memory):
        metrics = get_memory_metrics()

    assert metrics == {
        "total_bytes": 1000,
        "available_bytes": 600,
        "used_bytes": 400,
        "usage_percent": 40.0,
    }


def test_disk_metrics_include_capacity_and_path():
    disk = SimpleNamespace(total=10000, used=2500, free=7500, percent=25.0)
    with (
        patch("backend.app.monitoring.get_disk_path", return_value="."),
        patch("backend.app.monitoring.psutil.disk_usage", return_value=disk),
    ):
        metrics = get_disk_metrics()

    assert metrics["total_bytes"] == 10000
    assert metrics["free_bytes"] == 7500
    assert metrics["usage_percent"] == 25.0
