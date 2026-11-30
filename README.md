# EcoPulse 0.2.0 — Windows Desktop

Native Tkinter desktop prototype for system activity monitoring and approximate energy analytics.

IMPORTANT: displayed watts are a transparent CPU/RAM-based software estimate, not a physical wall-power measurement or certified meter.

## Features
- Native Windows desktop window (no browser required)
- CPU and RAM usage
- Approximate power in watts, refreshed about once per second
- Energy integration using measured elapsed time: J = W × s; Wh = J / 3600
- Local SQLite telemetry history
- Recent CPU-active process list
- Optional carbon calculation, disabled until a credible local grid factor is configured
- PyInstaller build script for a Windows executable

## Requirements
- Windows 10 or later
- Python 3.10–3.12, 64-bit recommended
- Standard Python installer with Tcl/Tk selected

## Run
Double-click scripts/install_and_run.bat, or use CMD:

    py -3 -m venv .venv
    .venv\Scripts\activate
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    python main.py

## Build EXE
Run scripts/build_exe.bat after a successful source run. Output: dist/EcoPulse.exe. Build on Windows for Windows. The EXE is unsigned.

## Timing and units
Watts (W) express power, not watts per second. EcoPulse targets one sample per second. Energy uses actual elapsed time: Joules = watts × elapsed seconds; Wh = joules / 3600.

## Data and privacy
Telemetry is stored locally at %LOCALAPPDATA%\EcoPulse\telemetry.sqlite3. No cloud upload is implemented.

## Accuracy limitations
There is no universal Windows API returning whole-computer wall power for every PC. CPU/RAM model values are estimates and can differ substantially from actual wall power. Per-process watts are intentionally not fabricated. Annual kWh is only a constant-load scenario, not a forecast.

See docs/ARCHITECTURE.md and docs/COMMANDS.md.
