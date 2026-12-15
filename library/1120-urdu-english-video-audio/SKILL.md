---
name: urdu-english-video-audio
description: >-
  Generate Urdu and English neural voiceovers with edge-tts, fetch synced LRC lyrics with
  syncedlyrics or faster-whisper, render RTL Noto Nastaliq Urdu and LTR English lyrics in
  Remotion, and mix voiceover with auto-ducked background music.
---

# Urdu & English Voiceover, Synced Lyrics, and Audio Mixing in Remotion

End-to-end workflow for producing bilingual Urdu + English voiceovers, timed song lyrics, Nastaliq/Latin typography, and frame-accurate audio ducking in Remotion.

---

## 1. Urdu & English Voiceover (`edge-tts` + `ffmpeg`)

### Voices
- **Urdu (Pakistan)**:
  - Male: `ur-PK-AsadNeural`
  - Female: `ur-PK-UzmaNeural`
- **English (US)**:
  - Male: `en-US-AndrewNeural`
  - Female: `en-US-AriaNeural`

### Bilingual Script Workflow
For bilingual Urdu + English scripts, **never** feed mixed Urdu script and English sentences into a single monolingual voice. Instead:
1. **Split segments by language** (Urdu segments vs. English segments).
2. **Generate separate MP3 files** per segment with `edge-tts`:
   ```powershell
   New-Item -ItemType Directory -Force -Path "public/audio/segments" | Out-Null
   edge-tts --voice ur-PK-AsadNeural --text "خوش آمدید، یہ ہماری اردو اور انگلش ویڈیو اسٹوڈیو کی جھلک ہے۔" --write-media "public/audio/segments/01-ur.mp3"
   edge-tts --voice en-US-AndrewNeural --text "Welcome to our bilingual programmatic video pipeline." --write-media "public/audio/segments/02-en.mp3"
   ```
3. **Inspect each segment's duration** with `ffprobe` (if needed to record exact voiceover speaking windows `[startSec, endSec]` for ducking), and **concatenate cleanly with FFmpeg** (normalizing sample rate to `44100 Hz` stereo so segments join with zero clicks or codec mismatches):
   ```powershell
   ffmpeg -y `
     -i "public/audio/segments/01-ur.mp3" `
     -i "public/audio/segments/02-en.mp3" `
     -filter_complex "[0:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo[a0];[1:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo[a1];[a0][a1]concat=n=2:v=0:a=1[outa]" `
     -map "[outa]" -c:a libmp3lame -q:a 2 "public/audio/voiceover.mp3"
   ```
   *(For `N` segments listed in `segments.txt` with identical format, `ffmpeg -y -f concat -safe 0 -i segments.txt -c:a libmp3lame -q:a 2 public/audio/voiceover.mp3` also works.)*

---

## 2. Song Lyrics (`syncedlyrics` + `faster-whisper` Fallback)

### Step A — Fetch Synced `.lrc` by Song Name & Artist
Try `--enhanced` (word-level LRC) first, then fall back to standard line-level synced `.lrc`:

```powershell
New-Item -ItemType Directory -Force -Path "public/lyrics" | Out-Null
syncedlyrics "<song> <artist>" --enhanced -o "public/lyrics/song.lrc"
if (-not (Test-Path "public/lyrics/song.lrc")) {
  syncedlyrics "<song> <artist>" -o "public/lyrics/song.lrc"
}
```

### Step B — Transcribe Local Audio with `faster-whisper` (Fallback or Local `.mp3`)
If no `.lrc` is found online or the user provides a local `.mp3`, transcribe it with `faster-whisper` (auto-detecting Urdu `"ur"` / English `"en"`) to generate timed lyrics JSON (`public/lyrics/song.json`) and/or `.lrc`:

```python
import json
from pathlib import Path
from faster_whisper import WhisperModel

audio_path = "public/audio/song.mp3"
out_json = Path("public/lyrics/song.json")
out_json.parent.mkdir(parents=True, exist_ok=True)

model = WhisperModel("small", device="cpu", compute_type="int8")
segments, info = model.transcribe(audio_path, word_timestamps=True)  # auto-detects ur / en

lyrics = [
    {
        "startSec": round(seg.start, 3),
        "endSec": round(seg.end, 3),
        "text": seg.text.strip(),
        "language": info.language,
    }
    for seg in segments
    if seg.text.strip()
]
out_json.write_text(json.dumps({"language": info.language, "lines": lyrics}, ensure_ascii=False, indent=2), encoding="utf-8")
```

---

## 3. Urdu / English Rendering in Remotion

### Fonts & Script Direction
Install `@remotion/google-fonts` (`npx remotion add @remotion/google-fonts`) and load both fonts deterministically:
- **Urdu script** (Arabic/Perso-Arabic Unicode block `[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]`):
  - Font: `Noto Nastaliq Urdu` (`import { loadFont as loadUrduFont } from "@remotion/google-fonts/NotoNastaliqUrdu"`)
  - Attributes: `dir="rtl"` and `lang="ur"`
  - Typography rules: Use generous `lineHeight` (`1.9` to `2.2`) and vertical padding so tall Nastaliq ascenders/descenders never clip.
- **English or Roman Urdu**:
  - Font: Clean sans-serif (`import { loadFont as loadSansFont } from "@remotion/google-fonts/Inter"` or `PlusJakartaSans`)
  - Attributes: `dir="ltr"` and `lang="en"`

### Parsing `.lrc` Timestamps into Frame Numbers
Parse `[mm:ss.xx]` (or `[mm:ss.xxx]`) timestamps into exact Remotion frame numbers (`Math.round(seconds * fps)`):

```ts
export type LyricLine = {
  readonly startSec: number;
  readonly endSec: number;
  readonly startFrame: number;
  readonly endFrame: number;
  readonly text: string;
  readonly isUrduScript: boolean;
};

const LRC_LINE_RE = /^\[(\d{1,2}):(\d{2})(?:\.(\d{1,3}))?\]\s*(.*)$/;
const URDU_SCRIPT_RE = /[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]/;
const INLINE_WORD_TAG_RE = /<\d{1,2}:\d{2}(?:\.\d{1,3})?>/g;

export const parseLrcToFrames = (
  lrcText: string,
  fps: number,
  totalDurationInFrames: number,
): LyricLine[] => {
  const raw: { sec: number; text: string }[] = [];
  for (const line of lrcText.split(/\r?\n/)) {
    const match = LRC_LINE_RE.exec(line.trim());
    if (!match) continue;
    const mins = Number(match[1]);
    const secs = Number(match[2]);
    const frac = match[3] ? Number(match[3].padEnd(3, "0")) / 1000 : 0;
    const cleanText = match[4].replace(INLINE_WORD_TAG_RE, "").trim();
    if (!cleanText) continue;
    raw.push({ sec: mins * 60 + secs + frac, text: cleanText });
  }
  raw.sort((a, b) => a.sec - b.sec);

  return raw.map((entry, idx) => {
    const nextSec = raw[idx + 1]?.sec ?? totalDurationInFrames / fps;
    const startFrame = Math.round(entry.sec * fps);
    const endFrame = Math.max(startFrame + 1, Math.round(nextSec * fps));
    return {
      startSec: entry.sec,
      endSec: nextSec,
      startFrame,
      endFrame,
      text: entry.text,
      isUrduScript: URDU_SCRIPT_RE.test(entry.text),
    };
  });
};
```

---

## 4. Audio Mixing & Automatic Ducking in Remotion

Place all audio assets under `public/audio/` and load them via `staticFile()` + `<Audio>` (from `@remotion/media`):
- **Voiceover Volume**: `1.0` (`<Audio src={staticFile("audio/voiceover.mp3")} volume={1} />`).
- **Background Music Volume Envelope**:
  - **Ducking when voiceover is speaking**: `0.15–0.20` (e.g., `0.18`), with smooth ~0.35s (`~10 frames` at 30fps) ramp transitions into and out of speech windows.
  - **Song-only / lyric-only sections** (no active voiceover): `0.65–0.80` (e.g., `0.72`).
  - **1-second fade-in** at composition start (`[0, 1 * fps]` → `0` to target volume).
  - **2-second fade-out** at composition end (`[durationInFrames - 2 * fps, durationInFrames]` → target volume to `0`).

```tsx
export type VoiceWindow = {
  readonly startSec: number;
  readonly endSec: number;
};

export const computeMusicVolume = (
  frame: number,
  fps: number,
  durationInFrames: number,
  voiceWindows: readonly VoiceWindow[],
  duckedVolume = 0.18,
  musicOnlyVolume = 0.72,
): number => {
  const rampFrames = Math.max(6, Math.round(0.35 * fps));

  // Proximity (0 = no voice, 1 = voice speaking) across all voiceover windows
  let duckFactor = 0;
  for (const w of voiceWindows) {
    const startF = Math.round(w.startSec * fps);
    const endF = Math.round(w.endSec * fps);
    if (frame >= startF && frame <= endF) {
      duckFactor = 1;
      break;
    }
    if (frame >= startF - rampFrames && frame < startF) {
      duckFactor = Math.max(duckFactor, (frame - (startF - rampFrames)) / rampFrames);
    } else if (frame > endF && frame <= endF + rampFrames) {
      duckFactor = Math.max(duckFactor, 1 - (frame - endF) / rampFrames);
    }
  }

  const targetVolume = musicOnlyVolume - duckFactor * (musicOnlyVolume - duckedVolume);

  // 1s fade-in and 2s fade-out multipliers
  const fadeIn = Math.min(1, Math.max(0, frame / (1 * fps)));
  const fadeOut = Math.min(1, Math.max(0, (durationInFrames - frame) / (2 * fps)));

  return targetVolume * fadeIn * fadeOut;
};
```

---

## 5. Anti-Slop & Typography Guardrails

- ❌ **Never** split Urdu script per character (`text.split("")`) for animations — isolated inline-block spans break Nastaliq contextual letter joining. ✅ Animate at the **line** or **space-separated word** level inside a `dir="rtl"` container.
- ❌ **Never** set `letterSpacing` or `textTransform: "uppercase"` on Urdu script (`isUrduScript === true`). ✅ Apply `letterSpacing: "normal"` and `lineHeight: 2.0`.
- ❌ **Never** use CSS `transition` or `@keyframes` in Remotion. ✅ Drive every opacity, scale, translate, and volume value from `useCurrentFrame()` + `interpolate()`.
- ❌ **Never** add `.agents/skills/` to `.gitignore` — keep shared project skills tracked so both Antigravity and GitHub Copilot load them.

---

## 6. Pre-Delivery Verification Gate

Before declaring a bilingual video task complete:
1. Verify `.agents/skills/urdu-english-video-audio/SKILL.md` is not ignored (`git check-ignore` exits `1`).
2. Verify all generated voiceover and background audio files in `public/audio/` have non-zero duration via `ffprobe`.
3. Render the composition with `npx remotion render <CompId> out/<file>.mp4` and inspect key Urdu + English lyric frames (`--frames=...`) to confirm proper RTL Nastaliq shaping with zero clipping.
4. Run `ffprobe -v error -show_streams out/<file>.mp4` to confirm **both** `codec_type=video` and `codec_type=audio` streams are present and valid.
