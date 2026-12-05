import logging
import threading
from collections import deque
from datetime import datetime, timezone


class RecentLogHandler(logging.Handler):
    def __init__(self, capacity=100):
        super().__init__()
        self._records = deque(maxlen=capacity)
        self._records_lock = threading.Lock()

    def emit(self, record):
        item = {
            "timestamp": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        with self._records_lock:
            self._records.appendleft(item)

    def recent(self, limit=50):
        with self._records_lock:
            return list(self._records)[:limit]


recent_logs = RecentLogHandler()


def configure_logging(level):
    logger = logging.getLogger("monitor_api")
    logger.setLevel(getattr(logging, level, logging.INFO))
    logger.propagate = False
    if not any(isinstance(handler, logging.StreamHandler) for handler in logger.handlers):
        stream = logging.StreamHandler()
        stream.setFormatter(logging.Formatter(
            "%(asctime)s %(levelname)s %(name)s %(message)s"
        ))
        logger.addHandler(stream)
    if recent_logs not in logger.handlers:
        logger.addHandler(recent_logs)
    return logger
