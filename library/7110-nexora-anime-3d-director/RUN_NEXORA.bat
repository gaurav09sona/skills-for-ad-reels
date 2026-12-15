@echo off
setlocal
cd /d "%~dp0"
if "%~1"=="" (echo Usage: RUN_NEXORA.bat "describe your animation" & exit /b 2)
if exist .venv\Scripts\python.exe (
  .venv\Scripts\python.exe scripts\create_and_produce.py --prompt "%*"
) else (
  py -3 scripts\create_and_produce.py --prompt "%*"
)
endlocal
