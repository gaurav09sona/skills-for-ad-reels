$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Speech
$synth = [System.Speech.Synthesis.SpeechSynthesizer]::new()
try {
  $synth.GetInstalledVoices() | ForEach-Object {
    [pscustomobject]@{
      Name = $_.VoiceInfo.Name
      Culture = $_.VoiceInfo.Culture.Name
      Gender = $_.VoiceInfo.Gender.ToString()
      Age = $_.VoiceInfo.Age.ToString()
      Enabled = $_.Enabled
    }
  } | Format-Table -AutoSize
} finally { $synth.Dispose() }
