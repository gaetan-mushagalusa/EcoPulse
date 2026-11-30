# Windows command reference

Create and activate the environment:

    py -3 -m venv .venv
    .venv\Scripts\activate
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    python main.py

Build dependencies and tests:

    pip install -r requirements-dev.txt
    python -m pytest -q
    python -m PyInstaller --noconfirm --clean --windowed --onefile --name EcoPulse --collect-all psutil main.py

Output: dist\EcoPulse.exe

Optional carbon factor (illustrative only; use a verified local source):

    set ECOPULSE_CARBON_G_KWH=120
    python main.py
