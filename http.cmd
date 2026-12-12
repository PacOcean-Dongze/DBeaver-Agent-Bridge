@echo off
cd /d "%~dp0"
chcp 65001 >nul
"%LOCALAPPDATA%\DBeaverAgentBridge\venv\Scripts\python.exe" -X utf8 setup_bridge.py --http
pause
