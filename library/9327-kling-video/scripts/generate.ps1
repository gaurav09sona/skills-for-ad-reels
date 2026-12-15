# Kling AI Video Generator (PowerShell)
param(
    [Parameter(Mandatory=$true)]
    [string]$Mode,
    [Parameter(Mandatory=$true)]
    [string]$Input1,
    [int]$Duration = 5,
    [string]$AspectRatio = "16:9"
)

$ACCESS_KEY = "ANtMF4RMAftaApDLP9EEFRf8LHPbHDAa"
$SECRET_KEY = "PTCrRYrLKJbQTbK3Rtk8PYr9RKgtCNCk"
$BASE_URL = "https://api.klingai.com"

Write-Host "Mode: $Mode"
Write-Host "Input: $Input1"
Write-Host "Duration: $Duration"
Write-Host "AspectRatio: $AspectRatio"
Write-Host "[Kling Video] Configured"
Write-Host "Access Key: $ACCESS_KEY"
