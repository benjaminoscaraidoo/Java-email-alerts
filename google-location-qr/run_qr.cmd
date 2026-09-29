@echo off
setlocal
set "QR_PYTHON=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if not exist "%QR_PYTHON%" (
    echo The bundled Python runtime could not be found. See README.md for Python setup.
    pause
    exit /b 1
)
pushd "%~dp0"
"%QR_PYTHON%" "%~dp0run_local.py" %*
set "QR_RESULT=%ERRORLEVEL%"
popd
if "%~1"=="" pause
exit /b %QR_RESULT%
