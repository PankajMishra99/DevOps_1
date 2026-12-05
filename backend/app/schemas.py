from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CPUReading(BaseModel):
    usage_percent: float
    logical_cores: int | None
    physical_cores: int | None
    frequency_mhz: float | None


class MemoryReading(BaseModel):
    total_bytes: int
    available_bytes: int
    used_bytes: int
    usage_percent: float


class DiskReading(BaseModel):
    path: str
    total_bytes: int
    used_bytes: int
    free_bytes: int
    usage_percent: float


class SystemOverview(BaseModel):
    recorded_at: datetime
    application_status: str
    api_status: str
    system_uptime_seconds: float
    application_uptime_seconds: float
    cpu: CPUReading
    memory: MemoryReading
    disk: DiskReading


class HistoryRecord(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    recorded_at: datetime
    cpu_percent: float
    memory_percent: float
    disk_percent: float
    system_uptime_seconds: float
    application_uptime_seconds: float
    application_status: str
