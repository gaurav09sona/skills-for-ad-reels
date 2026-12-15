@echo off
chcp 65001 >nul 2>&1

REM === Find working Python ===
set PYTHON=

REM Check common install locations first (skip WindowsApps stub)
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" --version >nul 2>&1
    if not errorlevel 1 (
        set "PYTHON=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
        goto :found
    )
)
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
    "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" --version >nul 2>&1
    if not errorlevel 1 (
        set "PYTHON=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
        goto :found
    )
)
if exist "%LOCALAPPDATA%\Programs\Python\Python310\python.exe" (
    "%LOCALAPPDATA%\Programs\Python\Python310\python.exe" --version >nul 2>&1
    if not errorlevel 1 (
        set "PYTHON=%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
        goto :found
    )
)

REM Fallback: try system python but verify it works
python --version >nul 2>&1
if not errorlevel 1 (
    set PYTHON=python
    goto :found
)

echo [ERROR] Python not found
echo Install from https://python.org
pause
exit /b 1

:found
echo Python: %PYTHON%
%PYTHON% --version

REM === Go to script dir ===
cd /d "%~dp0"

REM === Install deps ===
echo Installing deps...
%PYTHON% -m pip install -q Pillow numpy watchdog >nul 2>&1

REM === Create dirs ===
if not exist input-0 mkdir input-0
if not exist input-1 mkdir input-1
if not exist output-0 mkdir output-0
if not exist output-1 mkdir output-1

REM === Find and add ffmpeg to PATH ===
set "FFMPEG_DIR="
if exist "%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0-full_build\bin" (
    set "FFMPEG_DIR=%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0-full_build\bin"
    goto :ffmpegfound
)
if exist "C:\ffmpeg\bin" (
    set "FFMPEG_DIR=C:\ffmpeg\bin"
    goto :ffmpegfound
)
:ffmpegfound
if defined FFMPEG_DIR (
    set "PATH=%FFMPEG_DIR%;%PATH%"
    echo ffmpeg: found
) else (
    echo ffmpeg: not found (video features may not work)
)

echo.
echo Starting server...
echo.

REM === Open browser after delay ===
set PYTHONIOENCODING=utf-8
start "" /min cmd /c "timeout /t 3 /nobreak >nul && start http://localhost:8765"

REM === Run ===
%PYTHON% scripts\auto_processor.py

echo.
pause
