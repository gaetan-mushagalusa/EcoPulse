from __future__ import annotations
import queue
import threading
import time
import psutil
from .metrics import collect_snapshot, carbon_grams
from .storage import TelemetryStore

class MonitoringEngine:
    """Background worker targeting one snapshot per second."""
    def __init__(self, store: TelemetryStore):
        self.store = store
        self.events = queue.Queue()
        self._stop = threading.Event()
        self._thread = None
        self.total_joules = 0.0
        self.total_wh = 0.0
        self.total_co2_g = 0.0
        self._previous_time = None
        self._paused = False

    def start(self):
        if self._thread and self._thread.is_alive(): return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True, name='EcoPulseMonitor')
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread and self._thread.is_alive(): self._thread.join(timeout=2)

    def set_paused(self, paused): self._paused = bool(paused)

    def reset_session(self):
        self.total_joules = self.total_wh = self.total_co2_g = 0.0

    def _run(self):
        psutil.cpu_percent(interval=None)
        while not self._stop.is_set():
            started = time.monotonic()
            if not self._paused:
                try:
                    data = collect_snapshot(self._previous_time)
                    self._previous_time = data['timestamp']
                    dt = min(max(data['elapsed_s'], 0.1), 5.0)
                    delta_j = data['watts'] * dt
                    delta_wh = delta_j / 3600.0
                    self.total_joules += delta_j
                    self.total_wh += delta_wh
                    co2 = carbon_grams(delta_wh)
                    if co2 is not None: self.total_co2_g += co2
                    self.store.add_sample(data['watts'], dt, self.total_wh, data['cpu_percent'], data['ram_percent'])
                    data.update({'total_joules': self.total_joules, 'total_wh': self.total_wh,
                                 'total_co2_g': self.total_co2_g if co2 is not None else None})
                    self.events.put({'type': 'sample', 'data': data})
                except Exception as exc:
                    self.events.put({'type': 'error', 'message': str(exc)})
            self._stop.wait(max(0.0, 1.0 - (time.monotonic() - started)))
