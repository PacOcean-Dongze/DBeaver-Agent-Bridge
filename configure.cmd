@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
set "BASE=%USERPROFILE%\.dbeaver-agent-bridge"
set "PY=%BASE%\venv\Scripts\python.exe"
if not exist "%PY%" goto missing
if not exist "%BASE%\profiles.json" goto missing
if not exist "%BASE%\bridge.py" goto missing
"%PY%" -X utf8 setup_bridge.py configure
set "RC=%ERRORLEVEL%"
popd
pause
exit /b %RC%
:missing
echo 尚未完成安装。请先打开 agents 下对应客户端目录，双击 setup.cmd。
popd
pause
exit /b 1
