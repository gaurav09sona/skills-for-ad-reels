@echo off
setlocal
cd /d "%~dp0\.."
node --version || exit /b 1
for /f "tokens=1 delims=." %%V in ('node -p "process.versions.node"') do set NODE_MAJOR=%%V
if %NODE_MAJOR% LSS 22 (echo Node.js 22+ required & exit /b 1)
npm --version || exit /b 1
ffmpeg -version || (echo FFmpeg required & exit /b 1)
ffprobe -version || (echo ffprobe required & exit /b 1)
py -3 -m venv .venv || exit /b 1
.venv\Scripts\python.exe -m pip install --upgrade pip || exit /b 1
.venv\Scripts\python.exe -m pip install -r requirements.txt || exit /b 1
if not "%NEXORA_SKIP_VOICE_DOWNLOAD%"=="1" (
  .venv\Scripts\python.exe -m pip install piper-tts
  .venv\Scripts\python.exe scripts\download_voice_models.py
) else (
  echo NEXORA: User dialogue provided; neural voice download skipped.
)
npm install || exit /b 1
npx playwright install chromium || exit /b 1
if not exist web\lib\examples\jsm\loaders mkdir web\lib\examples\jsm\loaders
if not exist web\lib\examples\jsm\utils mkdir web\lib\examples\jsm\utils
copy /Y node_modules\three\build\three.module.js web\lib\three.module.js >nul
copy /Y node_modules\three\examples\jsm\loaders\GLTFLoader.js web\lib\examples\jsm\loaders\GLTFLoader.js >nul
copy /Y node_modules\three\examples\jsm\utils\BufferGeometryUtils.js web\lib\examples\jsm\utils\BufferGeometryUtils.js >nul
copy /Y node_modules\@pixiv\three-vrm\lib\three-vrm.module.js web\lib\three-vrm.module.js >nul
copy /Y node_modules\@pixiv\three-vrm-animation\lib\three-vrm-animation.module.js web\lib\three-vrm-animation.module.js >nul
.venv\Scripts\python.exe scripts\doctor.py
if errorlevel 1 exit /b 1
echo NEXORA runtime setup complete. No .env file is required for zero-asset mode.
endlocal
