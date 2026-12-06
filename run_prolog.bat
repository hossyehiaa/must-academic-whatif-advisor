@echo off
cd /d "%~dp0"
start "" cmd /c "ping -n 5 127.0.0.1 >nul & start http://localhost:8001"
swipl server.pl
pause
