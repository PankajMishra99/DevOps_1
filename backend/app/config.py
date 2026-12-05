import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


def get_database_url():
    return os.environ.get("DATABASE_URL", "sqlite:///./data/monitor.db")


def get_log_level():
    return os.environ.get("LOG_LEVEL", "INFO").upper()


def get_disk_path():
    return os.environ.get("MONITOR_DISK_PATH") or os.path.abspath(os.sep)
