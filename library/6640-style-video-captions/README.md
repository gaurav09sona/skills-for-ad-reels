# Style Video Captions Skill

Codex skill for transcribing videos with faster-whisper tiny and burning polished, non-generic captions using ASS/libass.

## Default Visual Direction

- Archivo Black typography
- White primary captions
- Electric-blue keyword emphasis in lightweight Barlow Condensed Italic
- Translucent ink-blue background
- Short pop/fade motion
- Safe positioning for vertical social video

## Usage

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ".\scripts\style-video-captions.ps1" `
  -InputVideo "C:\path\video.mp4"
```

Use an existing reviewed SRT:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ".\scripts\style-video-captions.ps1" `
  -InputVideo "C:\path\video.mp4" `
  -SubtitleFile "C:\path\captions.srt"
```

## Requirements

- Windows PowerShell
- Python 3.10+
- `faster-whisper`
- A full FFmpeg build containing the `subtitles`/libass filter

The included Archivo Black font is distributed under the SIL Open Font License.

## Privacy

This repository contains only skill code, design guidance, and the licensed font asset. Do not commit source videos, rendered outputs, transcripts containing private speech, credentials, environment files, or SSH keys.

Whisper tiny is fast and lightweight but can make transcription mistakes. Review proper names and important claims before publishing.
