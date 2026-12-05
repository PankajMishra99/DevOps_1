import logging
import time
from contextlib import asynccontextmanager
from pathlib import Path

import psutil
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import desc
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .config import get_database_url, get_log_level
from .database import create_database, get_db, initialize_database
from .logging_config import configure_logging, recent_logs
from .models import MonitoringRecord
from .monitoring import get_cpu_metrics, get_disk_metrics, get_memory_metrics, get_system_overview
from .schemas import CPUReading, DiskReading, HistoryRecord, MemoryReading, SystemOverview

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_ROOT = PROJECT_ROOT / "frontend"
logger = logging.getLogger("monitor_api")


def create_app(database_url=None):
    selected_database_url = database_url or get_database_url()
    engine, session_factory = create_database(selected_database_url)

    @asynccontextmanager
    async def lifespan(application):
        initialize_database(engine)
        logger.info("System monitoring API started")
        yield
        engine.dispose()
        logger.info("System monitoring API stopped")

    application = FastAPI(
        title="System Health Monitoring API",
        description="Local system and application health metrics with database-backed history.",
        version="1.0.0",
        lifespan=lifespan,
    )
    application.state.engine = engine
    application.state.session_factory = session_factory
    application.mount("/static", StaticFiles(directory=FRONTEND_ROOT), name="static")

    @application.middleware("http")
    async def log_http_request(request: Request, call_next):
        started = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - started) * 1000
        message = "HTTP %s %s status=%d duration_ms=%.2f"
        values = (request.method, request.url.path, response.status_code, duration_ms)
        if response.status_code >= 500:
            logger.error(message, *values)
        elif response.status_code >= 400:
            logger.warning(message, *values)
        else:
            logger.info(message, *values)
        return response

    @application.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception("Unhandled request error for %s %s", request.method, request.url.path)
        return JSONResponse(status_code=500, content={"detail": "An unexpected server error occurred."})

    @application.get("/", include_in_schema=False)
    def dashboard():
        return FileResponse(FRONTEND_ROOT / "index.html")

    @application.get("/health")
    def health():
        return {
            "status": "healthy",
            "service": "system-health-monitor",
        }

    @application.get("/api/system/cpu", response_model=CPUReading)
    def cpu():
        try:
            return get_cpu_metrics()
        except (OSError, ValueError, psutil.Error) as exc:
            logger.exception("Could not collect CPU metrics")
            raise HTTPException(status_code=503, detail="CPU metrics are temporarily unavailable.") from exc

    @application.get("/api/system/memory", response_model=MemoryReading)
    def memory():
        try:
            return get_memory_metrics()
        except (OSError, ValueError, psutil.Error) as exc:
            logger.exception("Could not collect memory metrics")
            raise HTTPException(status_code=503, detail="Memory metrics are temporarily unavailable.") from exc

    @application.get("/api/system/disk", response_model=DiskReading)
    def disk():
        try:
            return get_disk_metrics()
        except (OSError, ValueError, psutil.Error) as exc:
            logger.exception("Could not collect disk metrics")
            raise HTTPException(status_code=503, detail="Disk metrics are temporarily unavailable.") from exc

    @application.get("/api/system/overview", response_model=SystemOverview)
    def overview(session: Session = Depends(get_db)):
        try:
            snapshot = get_system_overview()
            session.add(MonitoringRecord(
                recorded_at=snapshot["recorded_at"],
                cpu_percent=snapshot["cpu"]["usage_percent"],
                memory_percent=snapshot["memory"]["usage_percent"],
                disk_percent=snapshot["disk"]["usage_percent"],
                system_uptime_seconds=snapshot["system_uptime_seconds"],
                application_uptime_seconds=snapshot["application_uptime_seconds"],
                application_status=snapshot["application_status"],
            ))
            session.commit()
            return snapshot
        except (OSError, ValueError, psutil.Error, SQLAlchemyError) as exc:
            session.rollback()
            logger.exception("Could not collect or persist system overview")
            raise HTTPException(
                status_code=503,
                detail="System overview is temporarily unavailable; check application logs.",
            ) from exc

    @application.get("/api/system/history", response_model=list[HistoryRecord])
    def history(
        limit: int = Query(default=20, ge=1, le=200),
        session: Session = Depends(get_db),
    ):
        records = session.query(MonitoringRecord).order_by(
            desc(MonitoringRecord.recorded_at)
        ).limit(limit).all()
        return records

    @application.get("/api/logs")
    def logs(limit: int = Query(default=30, ge=1, le=100)):
        return {"items": recent_logs.recent(limit)}

    return application


configure_logging(get_log_level())
app = create_app()
