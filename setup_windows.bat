@echo off
setlocal
cd /d "%~dp0"
echo [1/2] Creating virtual environment if needed...
if not exist .venv python -m venv .venv
echo [2/2] Installing dependencies...
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo Setup complete. Run start_securechat_windows.bat
pause
