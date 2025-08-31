:: FOR WINDOWS USERS
@echo off
REM Create virtual environment
python -m venv .venv
call .venv\Scripts\activate.bat

pip install -r requirements.txt

REM Start server in background
start "" python server.py --host 127.0.0.1 --port 8765 --out received_students.csv
REM Give it time to start
timeout /t 1 >nul

REM Send sorted-by-grade desc
python client.py sort --by grade --desc --send --ws ws://127.0.0.1:8765

REM Kill server (find python process and terminate)
taskkill /IM python.exe /F >nul 2>&1

echo Demo complete. See received_students.csv
