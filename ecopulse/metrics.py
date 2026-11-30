from __future__ import annotations
import platform
import time
from typing import Any
import psutil
from .config import BASE_SYSTEM_W, CPU_MODEL_MAX_W, RAM_W_PER_GB, CARBON_G_PER_KWH

def safe_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default

def estimate_power_w(cpu_percent: float, ram_used_gb: float) -> float:
    """Generic transparent model; not a physical power measurement."""
    cpu = max(0.0, min(float(cpu_percent), 100.0))
    return round(max(0.0, BASE_SYSTEM_W + CPU_MODEL_MAX_W * cpu / 100.0 + max(0.0, ram_used_gb) * RAM_W_PER_GB), 2)

def carbon_grams(energy_wh: float) -> float | None:
    if CARBON_G_PER_KWH in (None, ""):
        return None
    factor = safe_float(CARBON_G_PER_KWH, -1)
    if factor < 0:
        return None
    return max(0.0, energy_wh) / 1000.0 * factor

def collect_snapshot(previous_time: float | None = None) -> dict:
    now = time.time()
    cpu = psutil.cpu_percent(interval=None)
    mem = psutil.virtual_memory()
    ram_gb = mem.used / (1024 ** 3)
    processes = []
    for proc in psutil.process_iter(["name", "cpu_percent", "memory_percent"]):
        try:
            info = proc.info
            p_cpu = float(info.get("cpu_percent") or 0)
            if p_cpu >= 0.5:
                processes.append({"name": str(info.get("name") or "Unknown"), "cpu": round(p_cpu, 1), "ram": round(float(info.get("memory_percent") or 0), 1)})
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess, TypeError, ValueError):
            continue
    processes.sort(key=lambda x: x["cpu"], reverse=True)
    return {"timestamp": now, "elapsed_s": max(0.0, now - previous_time) if previous_time else 1.0,
            "watts": estimate_power_w(cpu, ram_gb), "cpu_percent": round(cpu, 1),
            "ram_percent": round(mem.percent, 1), "ram_used_gb": round(ram_gb, 2),
            "platform": platform.platform(), "processor": platform.processor() or "Unknown processor",
            "processes": processes[:5], "source": "Software estimate (CPU + RAM model)"}
