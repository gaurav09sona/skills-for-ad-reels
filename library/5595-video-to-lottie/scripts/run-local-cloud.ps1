param(
    [Parameter(Mandatory = $true)]
    [string]$Manifest,

    [string]$Output = "",
    [string]$Python = "",
    [string]$Ffmpeg = "",

    [string]$SshHost = "118.178.173.16",
    [string]$SshUser = "root",
    [string]$SshKey = "$env:USERPROFILE\.ssh\spl_baota_nopass_ed25519",
    [int]$LocalPort = 7860,
    [string]$RemoteHost = "127.0.0.1",
    [int]$RemotePort = 7861,
    [string]$RemoteEnvFile = "/www/wwwroot/spl-birefnet/.env",

    [string]$TokenEnvName = "BIRFNET_MATTING_TOKEN",
    [int]$MattingBatchSize = 8,
    [int]$MattingTimeoutSec = 900,
    [bool]$KeepWork = $true,
    [bool]$ReviewMatted = $true,

    [switch]$NoTunnel,
    [switch]$NoTokenFetch
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
$OutputEncoding = [System.Text.UTF8Encoding]::new()
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()
$env:PYTHONIOENCODING = "utf-8"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillDir = Split-Path -Parent $ScriptDir
$MainScript = Join-Path $ScriptDir "video_to_lottie.py"

function Resolve-FilePath {
    param(
        [string]$PathValue,
        [string]$Label
    )
    if ([string]::IsNullOrWhiteSpace($PathValue)) {
        return ""
    }
    $resolved = Resolve-Path -LiteralPath $PathValue -ErrorAction SilentlyContinue
    if (-not $resolved) {
        throw "$Label not found: $PathValue"
    }
    return $resolved.Path
}

function Test-PythonRuntime {
    param([string]$PythonPath)
    try {
        & $PythonPath -c "import PIL, numpy" *> $null
        return ($LASTEXITCODE -eq 0)
    } catch {
        return $false
    }
}

function Resolve-PythonRuntime {
    $candidates = @()
    if ($Python) { $candidates += $Python }
    if ($env:VIDEO_TO_LOTTIE_PYTHON) { $candidates += $env:VIDEO_TO_LOTTIE_PYTHON }
    $candidates += "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
    $pythonCmd = Get-Command python -ErrorAction SilentlyContinue
    if ($pythonCmd) { $candidates += $pythonCmd.Source }

    foreach ($candidate in $candidates) {
        $path = Resolve-Path -LiteralPath $candidate -ErrorAction SilentlyContinue
        if ($path -and (Test-PythonRuntime $path.Path)) {
            return $path.Path
        }
    }

    throw "No Python runtime with Pillow and NumPy found. Set VIDEO_TO_LOTTIE_PYTHON or pass -Python."
}

function Test-FfmpegRuntime {
    param([string]$FfmpegPath)
    try {
        & $FfmpegPath -hide_banner -loglevel error `
            -f lavfi -i "color=c=black:s=16x16:d=0.1:r=1" `
            -vf "fps=1,scale=16:16,pad=16:16:0:0:color=black" `
            -frames:v 1 -f null NUL *> $null
        return ($LASTEXITCODE -eq 0)
    } catch {
        return $false
    }
}

function Resolve-FfmpegRuntime {
    $candidates = @()
    if ($Ffmpeg) { $candidates += $Ffmpeg }
    if ($env:VIDEO_TO_LOTTIE_FFMPEG) { $candidates += $env:VIDEO_TO_LOTTIE_FFMPEG }
    $ffmpegCmd = Get-Command ffmpeg -ErrorAction SilentlyContinue
    if ($ffmpegCmd) { $candidates += $ffmpegCmd.Source }
    $candidates += "D:\Trae CN\resources\app\bin\ffmpeg.exe"

    $searchRoots = @("D:\Codex project", $SkillDir)
    foreach ($root in $searchRoots) {
        if (Test-Path -LiteralPath $root) {
            Get-ChildItem -LiteralPath $root -Filter "ffmpeg.exe" -Recurse -ErrorAction SilentlyContinue |
                Select-Object -First 30 |
                ForEach-Object { $candidates += $_.FullName }
        }
    }

    foreach ($candidate in $candidates) {
        $path = Resolve-Path -LiteralPath $candidate -ErrorAction SilentlyContinue
        if ($path -and (Test-FfmpegRuntime $path.Path)) {
            return $path.Path
        }
    }

    throw "No ffmpeg with fps/scale/pad filters found. Set VIDEO_TO_LOTTIE_FFMPEG or pass -Ffmpeg."
}

function Test-MattingHealth {
    param([int]$Port)
    try {
        $response = Invoke-RestMethod -Uri "http://127.0.0.1:$Port/health" -TimeoutSec 5
        return [bool]$response.ok
    } catch {
        return $false
    }
}

function Stop-StaleSshForward {
    param([int]$Port)

    $listeners = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    foreach ($listener in $listeners) {
        $process = Get-Process -Id $listener.OwningProcess -ErrorAction SilentlyContinue
        if ($process -and $process.ProcessName -eq "ssh") {
            Write-Host "[video-to-lottie-cloud] Stopping stale SSH tunnel pid=$($process.Id) on local port $Port"
            Stop-Process -Id $process.Id -Force
        }
    }
}

function Ensure-SshTunnel {
    if (Test-MattingHealth $LocalPort) {
        Write-Host "[video-to-lottie-cloud] Tunnel already healthy on 127.0.0.1:$LocalPort"
        return
    }
    if ($NoTunnel) {
        throw "Matting endpoint is not healthy on 127.0.0.1:$LocalPort and -NoTunnel was set."
    }

    Stop-StaleSshForward $LocalPort

    $keyPath = Resolve-FilePath $SshKey "SSH key"
    $forward = "$($LocalPort):$($RemoteHost):$($RemotePort)"
    $target = "$SshUser@$SshHost"
    $sshArgs = @(
        "-i", $keyPath,
        "-N",
        "-L", $forward,
        "-o", "ExitOnForwardFailure=yes",
        "-o", "ServerAliveInterval=30",
        $target
    )

    Write-Host "[video-to-lottie-cloud] Starting SSH tunnel: 127.0.0.1:$LocalPort -> $SshHost -> $($RemoteHost):$RemotePort"
    $process = Start-Process -FilePath "ssh.exe" -ArgumentList $sshArgs -WindowStyle Hidden -PassThru

    for ($i = 0; $i -lt 20; $i++) {
        Start-Sleep -Milliseconds 500
        if ($process.HasExited) {
            throw "SSH tunnel exited early with code $($process.ExitCode)."
        }
        if (Test-MattingHealth $LocalPort) {
            Write-Host "[video-to-lottie-cloud] Tunnel ready, pid=$($process.Id)"
            return
        }
    }

    throw "SSH tunnel started but matting health check did not pass on 127.0.0.1:$LocalPort."
}

function Ensure-MattingToken {
    $current = [Environment]::GetEnvironmentVariable($TokenEnvName, "Process")
    if ($current) {
        return
    }
    if ($NoTokenFetch) {
        throw "Environment variable $TokenEnvName is not set and -NoTokenFetch was set."
    }

    $keyPath = Resolve-FilePath $SshKey "SSH key"
    $target = "$SshUser@$SshHost"
    $remoteCommand = "awk -F= '/^MATTING_API_TOKEN=/{print `$2}' $RemoteEnvFile"
    $token = (& ssh.exe -i $keyPath -o BatchMode=yes $target $remoteCommand).Trim()
    if (-not $token) {
        throw "Could not read MATTING_API_TOKEN from $($target):$RemoteEnvFile"
    }
    Set-Item -Path "Env:$TokenEnvName" -Value $token
    Write-Host "[video-to-lottie-cloud] Loaded token into $TokenEnvName for this process"
}

$ManifestPath = Resolve-FilePath $Manifest "Manifest"
$PythonPath = Resolve-PythonRuntime
$FfmpegPath = Resolve-FfmpegRuntime

Ensure-SshTunnel
Ensure-MattingToken

$Endpoint = "http://127.0.0.1:$LocalPort/matte/batch"
$runArgs = @(
    $MainScript,
    "--manifest", $ManifestPath,
    "--ffmpeg", $FfmpegPath,
    "--matting-endpoint", $Endpoint,
    "--matting-endpoint-type", "fastapi",
    "--matting-token-env", $TokenEnvName,
    "--matting-batch-size", [string]$MattingBatchSize,
    "--matting-timeout-sec", [string]$MattingTimeoutSec
)

if ($Output) {
    $runArgs += @("--output", $Output)
}
if ($KeepWork) {
    $runArgs += "--keep-work"
}
if ($ReviewMatted) {
    $runArgs += "--review-matted"
}

Write-Host "[video-to-lottie-cloud] Python: $PythonPath"
Write-Host "[video-to-lottie-cloud] ffmpeg: $FfmpegPath"
Write-Host "[video-to-lottie-cloud] endpoint: $Endpoint"
Write-Host "[video-to-lottie-cloud] review matted: $ReviewMatted"

& $PythonPath @runArgs
exit $LASTEXITCODE
