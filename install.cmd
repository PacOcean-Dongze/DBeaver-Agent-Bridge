@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set "BASE=%LOCALAPPDATA%\DBeaverAgentBridge"
set "PY=%BASE%\venv\Scripts\python.exe"
if exist "%PY%" goto deps
py -3.13 -V >nul 2>&1
if not errorlevel 1 (
    py -3.13 -m venv "%BASE%\venv" || goto fail
    goto deps
)
python -c "import sys;assert sys.version_info[:2]==(3,13)" >nul 2>&1
if not errorlevel 1 (
    python -m venv "%BASE%\venv" || goto fail
    goto deps
)
if exist "%LocalAppData%\Programs\Python\Python313\python.exe" goto create
echo Python 3.13 x64 is needed. Installing via Windows Package Manager...
winget install -e --id Python.Python.3.13 --scope user --architecture x64 --source winget || goto fail
:create
"%LocalAppData%\Programs\Python\Python313\python.exe" -m venv "%BASE%\venv" || goto fail
:deps
"%PY%" -m pip install --disable-pip-version-check --only-binary=:all: -r requirements.txt || goto fail
"%PY%" -X utf8 test_bridge.py || goto fail
"%PY%" -X utf8 setup_bridge.py || goto fail
echo Setup finished. Restart your agent.
pause
exit /b 0
:fail
echo Setup failed. Check network, Python 3.13 x64 and the message above.
pause
exit /b 1
