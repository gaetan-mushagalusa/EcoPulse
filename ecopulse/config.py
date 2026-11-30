from pathlib import Path
import os

APP_NAME = "EcoPulse"
APP_VERSION = "0.2.0"

def app_data_dir() -> Path:
    if os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local"))
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
    folder = base / APP_NAME
    folder.mkdir(parents=True, exist_ok=True)
    return folder

DATA_DIR = app_data_dir()
DB_PATH = DATA_DIR / "telemetry.sqlite3"
BASE_SYSTEM_W = float(os.environ.get("ECOPULSE_BASE_W", "5.0"))
CPU_MODEL_MAX_W = float(os.environ.get("ECOPULSE_CPU_MODEL_MAX_W", "35.0"))
RAM_W_PER_GB = float(os.environ.get("ECOPULSE_RAM_W_PER_GB", "0.35"))
CARBON_G_PER_KWH = os.environ.get("ECOPULSE_CARBON_G_KWH")
