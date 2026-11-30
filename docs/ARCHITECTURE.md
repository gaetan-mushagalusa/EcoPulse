# Architecture

- main.py launches a native Tkinter desktop application.
- Tkinter runs on the main thread; the monitoring worker runs in a daemon thread.
- psutil collects CPU and RAM activity.
- The application estimates power, integrates energy with measured elapsed time, and stores telemetry in SQLite.
- The GUI reads worker events through a thread-safe queue.

## Accuracy
There is no universal Windows API returning whole-computer wall power for every PC. CPU package energy counters, when available, are not equivalent to total wall power and need hardware-specific validation. The current generic CPU/RAM result is explicitly an estimate.

## Future
Validated hardware sensor adapters, calibration against an external power meter, CSV export, configurable sampling, compatibility tests, and signed installer.
