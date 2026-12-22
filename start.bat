@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  where py >nul 2>nul
  if errorlevel 1 (
    python -m venv .venv
  ) else (
    py -3 -m venv .venv
  )
  if errorlevel 1 goto failure
)
set "PY=.venv\Scripts\python.exe"
"%PY%" -m pip --version >nul 2>nul
if errorlevel 1 (
  "%PY%" -m ensurepip --upgrade || goto failure
)
"%PY%" -m pip install -r backend\requirements.txt || goto failure
if not defined PORT set PORT=5000
echo Open http://127.0.0.1:%PORT%/#demo for the demo or select a live source.
"%PY%" backend\app.py || goto failure
exit /b 0
:failure
echo Setup failed. Check that Python 3.11 or newer and pip are installed.
pause
exit /b 1
