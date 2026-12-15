param(
  [Parameter(Mandatory=$true)][string]$TextPath,
  [Parameter(Mandatory=$true)][string]$OutputPath,
  [string]$Voice = "",
  [ValidateRange(-10,10)][int]$Rate = 0
)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Speech
$synth = [System.Speech.Synthesis.SpeechSynthesizer]::new()
try {
  if ($Voice) { $synth.SelectVoice($Voice) }
  else {
    $zh = $synth.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -eq "zh-CN" } | Select-Object -First 1
    if ($zh) { $synth.SelectVoice($zh.VoiceInfo.Name) }
  }
  $synth.Rate = $Rate
  $synth.SetOutputToWaveFile($OutputPath)
  $synth.Speak([IO.File]::ReadAllText($TextPath, [Text.Encoding]::UTF8))
} finally { $synth.Dispose() }

