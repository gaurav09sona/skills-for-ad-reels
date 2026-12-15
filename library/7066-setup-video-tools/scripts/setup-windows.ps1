# Setup alat video untuk plugin video-skills (Windows 10/11)
# Pasang: Node.js LTS, FFmpeg, Python 3.12 (guna winget), kemudian
# salin engine ke %USERPROFILE%\video-studio dan pasang Remotion + faster-whisper.
param(
  [string]$EngineSrc = (Join-Path $PSScriptRoot "..\..\..\engine"),
  [string]$Dest = (Join-Path $env:USERPROFILE "video-studio")
)
$ErrorActionPreference = "Stop"

function Refresh-Path {
  $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" +
              [Environment]::GetEnvironmentVariable("Path", "User")
}
function Has($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }

if (-not (Has "winget")) {
  Write-Error "winget tiada. Pasang 'App Installer' dari Microsoft Store, kemudian cuba lagi."
}

$pkgs = @(
  @{ cmd = "node";   id = "OpenJS.NodeJS.LTS" },
  @{ cmd = "ffmpeg"; id = "Gyan.FFmpeg" },
  @{ cmd = "python"; id = "Python.Python.3.12" }
)
foreach ($p in $pkgs) {
  Refresh-Path
  # 'python' di Windows boleh jadi shortcut Microsoft Store yang palsu; semak versi betul-betul jalan
  $ok = (Has $p.cmd) -and ($p.cmd -ne "python" -or ((& python --version 2>&1) -match "Python 3"))
  if ($ok) { Write-Host "[OK] $($p.cmd) sudah ada" -ForegroundColor Green; continue }
  Write-Host "[..] Pasang $($p.id)" -ForegroundColor Yellow
  winget install --id $p.id -e --silent --accept-package-agreements --accept-source-agreements
}
Refresh-Path

Write-Host "[..] Salin engine ke $Dest"
New-Item -ItemType Directory -Force -Path $Dest | Out-Null
Copy-Item -Recurse -Force (Join-Path $EngineSrc "*") $Dest

Push-Location $Dest
try {
  Write-Host "[..] npm install (Remotion)"
  npm install --no-fund --no-audit
  npx remotion browser ensure

  Write-Host "[..] Python venv + faster-whisper + MoviePy"
  if (-not (Test-Path ".venv")) { python -m venv .venv }
  & .\.venv\Scripts\python.exe -m pip install --upgrade pip -q
  & .\.venv\Scripts\python.exe -m pip install -q faster-whisper moviepy numpy
} finally { Pop-Location }

Write-Host ""
Write-Host "SIAP. Engine di: $Dest" -ForegroundColor Green
Write-Host "Cuba: & `"$Dest\.venv\Scripts\python.exe`" `"$Dest\edit.py`" video.mp4 --style bold-pop"
Write-Host "Nota: tutup & buka semula terminal/Claude Code supaya PATH baru dikesan."
