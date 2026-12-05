from datetime import datetime, timezone

from sqlalchemy.orm import Session

from backend.app.database import create_database, initialize_database
from backend.app.models import MonitoringRecord


def test_monitoring_record_is_persisted_and_queryable():
    engine, _ = create_database("sqlite://")
    initialize_database(engine)
    with Session(engine) as session:
        session.add(MonitoringRecord(
            recorded_at=datetime.now(timezone.utc),
            cpu_percent=10.0,
            memory_percent=30.0,
            disk_percent=40.0,
            system_uptime_seconds=100.0,
            application_uptime_seconds=10.0,
            application_status="healthy",
        ))
        session.commit()
        record = session.query(MonitoringRecord).one()

    assert record.cpu_percent == 10.0
    assert record.system_uptime_seconds == 100.0
    assert record.application_status == "healthy"
    engine.dispose()
