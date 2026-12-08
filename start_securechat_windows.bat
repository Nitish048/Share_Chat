@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Run setup_windows.bat first.
  pause
  exit /b 1
)
start "SecureChat Relay" cmd /k ".venv\Scripts\python.exe relay_server.py"
timeout /t 2 /nobreak >nul
start "SecureChat Web UI" cmd /k ".venv\Scripts\python.exe web_ui_server.py"
timeout /t 2 /nobreak >nul
start http://127.0.0.1:8000
echo SecureChat started. Open the browser in two separate profiles or devices on the same host.
