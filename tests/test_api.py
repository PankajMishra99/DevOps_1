from datetime import datetime, timezone
from unittest.mock import patch


def overview_fixture():
    return {
        "recorded_at": datetime(2026, 12, 4, tzinfo=timezone.utc),
        "application_status": "healthy",
        "api_status": "healthy",
        "system_uptime_seconds": 2500.0,
        "application_uptime_seconds": 25.5,
        "cpu": {
            "usage_percent": 12.5,
            "logical_cores": 8,
            "physical_cores": 4,
            "frequency_mhz": 2400.0,
        },
        "memory": {
            "total_bytes": 1000,
            "available_bytes": 600,
            "used_bytes": 400,
            "usage_percent": 40.0,
        },
        "disk": {
            "path": "/",
            "total_bytes": 10000,
            "used_bytes": 2500,
            "free_bytes": 7500,
            "usage_percent": 25.0,
        },
    }


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "system-health-monitor"}


def test_metric_endpoints(client):
    with (
        patch("backend.app.main.get_cpu_metrics", return_value=overview_fixture()["cpu"]),
        patch("backend.app.main.get_memory_metrics", return_value=overview_fixture()["memory"]),
        patch("backend.app.main.get_disk_metrics", return_value=overview_fixture()["disk"]),
    ):
        cpu = client.get("/api/system/cpu")
        memory = client.get("/api/system/memory")
        disk = client.get("/api/system/disk")

    assert cpu.status_code == memory.status_code == disk.status_code == 200
    assert cpu.json()["usage_percent"] == 12.5
    assert memory.json()["usage_percent"] == 40.0
    assert disk.json()["usage_percent"] == 25.0


def test_overview_persists_history(client):
    with patch("backend.app.main.get_system_overview", return_value=overview_fixture()):
        overview = client.get("/api/system/overview")

    assert overview.status_code == 200
    assert overview.json()["application_status"] == "healthy"
    assert overview.json()["system_uptime_seconds"] == 2500.0
    assert overview.json()["cpu"]["usage_percent"] == 12.5

    history = client.get("/api/system/history")
    assert history.status_code == 200
    assert len(history.json()) == 1
    assert history.json()[0]["memory_percent"] == 40.0


def test_history_limit_is_bounded(client):
    assert client.get("/api/system/history?limit=0").status_code == 422
    assert client.get("/api/system/history?limit=201").status_code == 422


def test_metric_failure_is_logged_and_returns_service_unavailable(client):
    with patch("backend.app.main.get_system_overview", side_effect=OSError("test metric failure")):
        response = client.get("/api/system/overview")

    assert response.status_code == 503
    assert response.json()["detail"] == "System overview is temporarily unavailable; check application logs."
    log_response = client.get("/api/logs")
    assert log_response.status_code == 200
    assert any("Could not collect or persist system overview" in item["message"]
               for item in log_response.json()["items"])
