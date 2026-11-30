from __future__ import annotations
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

class TelemetryStore:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as con:
            con.execute('''CREATE TABLE IF NOT EXISTS samples (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp_utc TEXT NOT NULL,
                watts REAL NOT NULL,
                elapsed_seconds REAL NOT NULL,
                energy_wh_total REAL NOT NULL,
                cpu_percent REAL NOT NULL,
                ram_percent REAL NOT NULL)''')

    def _connect(self):
        return sqlite3.connect(self.db_path, timeout=10)

    def add_sample(self, watts, elapsed_seconds, energy_wh_total, cpu_percent, ram_percent):
        stamp = datetime.now(timezone.utc).isoformat(timespec='seconds')
        with self._connect() as con:
            con.execute('INSERT INTO samples(timestamp_utc, watts, elapsed_seconds, energy_wh_total, cpu_percent, ram_percent) VALUES (?, ?, ?, ?, ?, ?)',
                        (stamp, watts, elapsed_seconds, energy_wh_total, cpu_percent, ram_percent))

    def recent_samples(self, limit=60):
        with self._connect() as con:
            return con.execute('SELECT timestamp_utc, watts FROM samples ORDER BY id DESC LIMIT ?', (max(1, int(limit)),)).fetchall()
