@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PYTHONUNBUFFERED=1"
set "LOG=%~dp0startup.log"
echo Starting Photo Archive Mapper > "%LOG%"
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv >> "%LOG%" 2>&1
  if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt >> "%LOG%" 2>&1
if errorlevel 1 goto fail
echo Server starting. Keep this window open.
echo Log: "%LOG%"
".venv\Scripts\python.exe" app\main.py >> "%LOG%" 2>&1
if errorlevel 1 goto fail
exit /b 0
:fail
echo Startup failed. See log below:
type "%LOG%"
pause
exit /b 1
