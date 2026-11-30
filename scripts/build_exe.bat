@echo off
setlocal
cd /d "%~dp0\.."
if not exist ".venv\Scripts\python.exe" (echo Run scripts\install_and_run.bat once first.& pause & exit /b 1)
call ".venv\Scripts\activate.bat"
python -m pip install -r requirements-dev.txt
if errorlevel 1 goto error
python -m PyInstaller --noconfirm --clean --windowed --onefile --name EcoPulse --collect-all psutil main.py
if errorlevel 1 goto error
echo Build complete: dist\EcoPulse.exe
pause
goto end
:error
echo Build failed. See error above.
pause
exit /b 1
:end
endlocal
