@echo off
setlocal
cd /d "%~dp0\.."
echo ===== ECOPULSE INSTALL AND RUN =====
where py >nul 2>nul
if errorlevel 1 (echo Python Launcher not found. Install Python 3.10-3.12 and enable Add Python to PATH.& pause & exit /b 1)
if not exist ".venv\Scripts\python.exe" (py -3 -m venv .venv)
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
if errorlevel 1 goto error
pip install -r requirements.txt
if errorlevel 1 goto error
python main.py
goto end
:error
echo Installation or launch failed. See error above.
pause
exit /b 1
:end
endlocal
