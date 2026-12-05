from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class MonitoringRecord(Base):
    __tablename__ = "monitoring_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    cpu_percent: Mapped[float] = mapped_column(Float)
    memory_percent: Mapped[float] = mapped_column(Float)
    disk_percent: Mapped[float] = mapped_column(Float)
    system_uptime_seconds: Mapped[float] = mapped_column(Float)
    application_uptime_seconds: Mapped[float] = mapped_column(Float)
    application_status: Mapped[str] = mapped_column(String(32), default="healthy")
