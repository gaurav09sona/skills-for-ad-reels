# Audio

Audio problems lose viewers faster than picture problems. Mix order: **dialogue → music → SFX → loudness**.

## Loudness targets (integrated, EBU R128 / ITU-R BS.1770)

| Destination | Integrated | True peak | Notes / source |
|---|---|---|---|
| YouTube (long + Shorts) | **-14 LUFS** (±1) | ≤ -1 dBTP | YouTube turns louder content down to ~-14, never up. Not in official docs; widely measured via *Stats for nerds → content loudness* (productionadvice.co.uk, frame.io guide; fetched 22-11-2026) |
| TikTok / Reels / Facebook | **-14 LUFS** (some push -12…-10 for "loud") | ≤ -1 dBTP | **No published target** (forasoft.com 2026 comparison, fetched 22-11-2026). -14 is the safe common master |
| Discord / web embeds / no normalisation | -16 LUFS | ≤ -1.5 dBTP | no normaliser: don't be the loudest clip in chat; AAC at low bitrate overshoots peaks |
| Podcast / voice-only | -16 LUFS (stereo) | ≤ -1 dBTP | Apple/Spotify spoken-word practice |
| Master / archive | -14 LUFS, or -23 if it may go to TV | ≤ -1 dBTP | EBU R128 broadcast = -23 ±0.5 LUFS, -1 dBTP |

LRA (loudness range): ≤ 8 LU for phone-first content, ≤ 11 general, ≤ 15 cinematic. QC warns above 15.

### Measure (ffmpeg)
```powershell
ffmpeg -hide_banner -nostats -i out.mp4 -map 0:a:0 -af ebur128=peak=true:framelog=verbose -f null - 2>&1 | Select-String "I:|LRA:|Peak:"
ffmpeg -hide_banner -nostats -i out.mp4 -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null -   # loudnorm's own measure
```
`ebur128` and `loudnorm`'s first pass can differ by ~0.5 LU (different implementation); QC uses ebur128.

### Normalise
`python scripts/loudnorm.py in.mp4 out.mp4 --target youtube` – two passes, `linear=true` (pure gain when the
peaks allow; otherwise ffmpeg falls back to dynamic mode and the script tells you). Video is stream-copied.
Verified: -32.2 → -13.5 LUFS, linear mode, QC PASS. Normalise the **final mix**, not the stems.
In VEGAS: it has loudness meters (Master Bus window, meter options; menu location not verified on this install) –
fine for a rough look while mixing; for delivery render, then measure/normalise with ffmpeg.

## Dialogue first

- Clean: high-pass 80 Hz (`highpass=f=80`), light de-noise (`afftdn=nf=-25`), de-ess if needed.
- Level: speech peaks around -6…-3 dBFS before the final normalisation; gentle compression 3:1 (`acompressor=threshold=-18dB:ratio=3:attack=10:release=150`).
- Consistent between takes: same EQ chain per mic; match loudness of each clip (`loudnorm` per clip only for VO).

## Music under voice (ducking)

- Music bed under speech sits **18–24 dB below** the voice level perceptually: in practice music event/track
  at -18…-24 dB while speaking, -6…-10 dB without speech. Rise between sentences only if the gap > ~1.5 s.
- Duck attack 100–200 ms (start ~150 ms before the voice), release 300–600 ms.
- Options:
  1. **ffmpeg sidechain** (automatic): see `ffmpeg.md` → *Ducking* (verified syntax). Threshold 0.02–0.05, ratio 6–10, attack 20, release 300–500.
  2. **Keyframed volume** (exact, what an editor does): VEGAS volume envelope on the music track (proposal in `vegas-build-proposals.md`; current builder has only fades + per-track dB); in ffbuild split the music into events per speech region with `gainDb` and short fades, or use `volume` with `enable`.
- Never duck to silence; never let the music melody fight the voice frequencies (cut 1–4 kHz on music by 2–4 dB if needed: `equalizer=f=2500:t=q:w=1:g=-3`).

## Fades

- Every audio event edge not on silence: 10–30 ms fade (kills clicks). ffbuild/VegasBuild: `fadeIn`/`fadeOut`.
- Music start: from a downbeat with no fade, or 0.3–1 s fade. Music end: on the song's ending, or 2–4 s fade aligned to a bar line.
- Crossfade music pieces 0.5–2 s on bar lines; equal-power curve (VEGAS "smooth"/ffmpeg `acrossfade=c1=qsin:c2=qsin`).

## No clipping

- Mix bus peaks ≤ -1 dBTP after encoding (AAC adds overshoot: leave -1.5 dBTP for 128 kbps and below).
- Summing tracks adds level: ffbuild mixes with `amix normalize=0` (true sum, like VEGAS) → check peaks; QC fails > -1 dBTP.
- Final safety limiter (ffmpeg): `alimiter=limit=0.89:level=false` (≈ -1 dBFS sample peak) before `loudnorm`, or rely on loudnorm's TP.

## Formats

Delivery audio: AAC-LC 48 kHz stereo, 256–320 kbps (YouTube recommends 384 kbps stereo); Opus 128–160 kbps in WebM;
masters: PCM 24-bit 48 kHz. Mono VO → upmix to dual-mono stereo (ffbuild does it).
