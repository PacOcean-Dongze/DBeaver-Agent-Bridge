@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0..\.." || exit /b 1
if not exist "install.cmd" (
    echo Extract the complete ZIP before running setup.
    pause
    exit /b 1
)
call install.cmd workbuddy
set "RC=%ERRORLEVEL%"
popd
exit /b %RC%
