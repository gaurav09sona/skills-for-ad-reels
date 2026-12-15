param(
    [Parameter(Mandatory = $true)]
    [string]$InputVideo,
    [string]$SubtitleFile,
    [string]$OutputDir,
    [string]$Language = "es"
)

$ErrorActionPreference = "Stop"
$skillDir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$fontDir = Join-Path $skillDir "assets\fonts"
$input = (Get-Item -LiteralPath $InputVideo).FullName
$inputItem = Get-Item -LiteralPath $input
if (-not $OutputDir) { $OutputDir = $inputItem.DirectoryName }
$base = [System.IO.Path]::GetFileNameWithoutExtension($input)

function Find-Python {
    $bundled = Join-Path $env:USERPROFILE ".cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
    if (Test-Path -LiteralPath $bundled) { return $bundled }

    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd -and $cmd.Source -notmatch "WindowsApps") { return $cmd.Source }

    throw "Python was not found. Install Python 3.10+ and faster-whisper."
}

$python = Find-Python

$ffmpeg = Get-Command ffmpeg -ErrorAction SilentlyContinue
if ($ffmpeg) {
    $ffmpeg = $ffmpeg.Source
} else {
    $ffmpeg = Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages" -Recurse -Filter ffmpeg.exe -ErrorAction SilentlyContinue |
        Where-Object { $_.FullName -match "Gyan.FFmpeg" } |
        Select-Object -First 1 -ExpandProperty FullName
}
if (-not $ffmpeg) { throw "A full ffmpeg build with libass was not found." }

if (-not $SubtitleFile) {
    $SubtitleFile = Join-Path $OutputDir "$base`_subtitulos_whisper_tiny.srt"
    & $python (Join-Path $skillDir "scripts\transcribe_tiny.py") $input $SubtitleFile --language $Language
    if ($LASTEXITCODE -ne 0) { throw "Whisper transcription failed." }
}

$SubtitleFile = (Get-Item -LiteralPath $SubtitleFile).FullName
$assFile = Join-Path $OutputDir "$base`_subtitulos_estilo.ass"
$outputVideo = Join-Path $OutputDir "$base`_subtitulos_estilo.mp4"
$preview = Join-Path $OutputDir "$base`_subtitulos_preview.jpg"

& $python (Join-Path $skillDir "scripts\make_styled_ass.py") $SubtitleFile $assFile
if ($LASTEXITCODE -ne 0) { throw "ASS generation failed." }

$assEscaped = $assFile.Replace("\", "/").Replace(":", "\:")
$fontEscaped = $fontDir.Replace("\", "/").Replace(":", "\:")
$filter = "subtitles='$assEscaped':fontsdir='$fontEscaped'"

& $ffmpeg -y -hide_banner -i $input -vf $filter -c:v libx264 -preset medium -crf 18 -c:a copy -movflags +faststart $outputVideo
if ($LASTEXITCODE -ne 0) { throw "Caption render failed." }

& $ffmpeg -y -hide_banner -ss 00:00:05 -i $outputVideo -frames:v 1 -update 1 -q:v 2 $preview
if ($LASTEXITCODE -ne 0) { throw "Preview generation failed." }

Write-Host "Created:"
Write-Host $SubtitleFile
Write-Host $assFile
Write-Host $outputVideo
Write-Host $preview
