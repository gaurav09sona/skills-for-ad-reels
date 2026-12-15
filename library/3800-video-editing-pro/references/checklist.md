# QC and final review

## Automatic QC (`scripts/qc.py`)

```powershell
python scripts/qc.py out.mp4 --profile shorts --fps 60 --duration 42.0 --sheet out/sheet.png --json out/qc.json
python scripts/qc.py out.mp4 --profile discord --max-mb 20          # size-capped
python scripts/qc.py demo.mp4 --profile youtube --allow-freeze       # screen recordings / slides: freezes = WARN
```
Profiles: `youtube`, `youtube4k`, `shorts`, `tiktok`, `reels`, `feed`, `discord`, `master`, `broadcast`
(resolution, codecs, LUFS target ±tol, true-peak max, size/duration caps); any flag overrides the profile.

| Check | FAIL when | Note |
|---|---|---|
| duration | ≠ expected ± 0.1 s; > platform max | |
| resolution / odd size | ≠ expected; odd width/height | |
| fps | ≠ expected; WARN on VFR | |
| codecs, pixel format | ≠ expected; delivery profiles need yuv420p | |
| colour tags | WARN: full range, untagged HD, non-709 | |
| audio format | FAIL no audio when a codec is expected; WARN ≠ 48 kHz | |
| faststart | WARN moov at end | |
| black (blackdetect, ≥ 0.5 s) | in the middle, unless allowed (`--allow-black 15.6-16.3`; `ffbuild --qc` passes the gaps and fades of the job) | WARN at start/end (fades) – but shorts need frame 1 |
| framing (cropdetect) | — | WARN on letterbox/pillarbox bars (`--allow-bars` for an intended 2.39 look); on verticals it means the material was not framed for 9:16 |
| freeze (freezedetect, ≥ 2 s) | anywhere (`--allow-freeze` → WARN); still frames inside an intended black are OK | |
| bitrate | above the quality level's range (`--min-kbps/--max-kbps/--quality`, passed by `ffbuild --qc`) | WARN below 0.10 bits/pixel (grain, dark gradients, smoke → blocks and banding) or below the level's range |
| unique frames (mpdecimate) | `--motion` (gaming, sports; `render.qc.motion`) and < 80 % unique frames | WARN at ≥ 50 fps without `--motion`: duplicated frames = fake 60/120 fps |
| cadence | `--motion` and single repeated frames at a regular spacing (fps conversion, e.g. 55 -> 60: judder) | WARN without `--motion`; fix with `docs/frame-rates.md` |
| colour cast | never | WARN when a strong tint (chroma > `--cast-max` 16) lasts >= `--cast-seconds` 6 s: washes are short accents |
| exposure (signalstats) | — | WARN when > 25 % of the sampled frames are near-black outside intended black (lift the mids; titles must read) |
| grade consistency | — | WARN on shots much warmer/cooler than the rest, or much brighter than the rest of a dark piece (fire, flashes and explosions trigger it on purpose: confirm they are intended) |
| crops (`--crops`, automatic in `ffbuild --qc`) | — | 1:1 full-resolution crops (centre + upper band) at 25/50/75 %: judge grain, banding, blocks, sharpness as a viewer sees them |
| silence (≥ 2 s under -50 dB) | in the middle | WARN at start/end |
| loudness (ebur128) | outside target ± tol; unmeasurable | |
| true peak | > max (default -1 dBTP) | |
| LRA | WARN > 15 LU | |

Exit 0 = PASS (warnings allowed), 1 = FAIL, 2 = could not analyse.

**The contact sheet is part of QC, not decoration.** `--sheet` writes large tiles (640 px wide for 16:9 in a
4×4 grid, 360×640 for 9:16 in a 6×2 grid; `--tile`, `--sheet-cols`, `--sheet-rows` to change), each frame taken
with an exact seek so the printed time is the real time, a cyan centre line, and with `--safe universal`
(automatic for verticals in `ffbuild --qc`) the platform safe zone in red. Look at **every tile** (Read tool),
verticals with extra care:
- text centred on the cyan line, fully inside the red box, never under the platform UI (bottom 35 %, right 18 %);
- no text over text, no text over faces, no double text during transitions;
- no bars or cut-off content at the edges (the QC also warns on bars);
- captions readable at that tile size (= roughly a phone at arm's length);
- grade consistent shot to shot.
Then extract single frames at full size around anything doubtful (`ffmpeg -ss T -i out.mp4 -frames:v 1 f.png`).

## Final review before delivery (human-level, do it)

Picture
- [ ] Frame 1 is strong (shorts: hook visible, no black/logo intro); last frame intended (loop or end card)
- [ ] No flash frames, gaps, or 1-frame leftovers at cuts (scrub every cut; `blackdetect` won't see 1 frame)
- [ ] Contact sheet checked tile by tile (centring, safe zone, overlaps, double text in fades, bars, faces covered)
- [ ] Every caption readable at phone size, inside the safe zone, on screen long enough, no typos (names, prices, URLs, accents ñ/á)
- [ ] Transcript proofread before burning captions (`captions.py fix`): Whisper invents words at gaps and splits numbers
- [ ] Derivatives (shorts, 9:16) share the approved master's typography, colours and tone (`vertical.md`)
- [ ] Same caption style/position everywhere; brand colours right; logo not stretched
- [ ] No colour shift vs source (washed/crushed = range problem); skin tones consistent
- [ ] Zooms/pans motivated and eased; no soft over-zoomed shots
- [ ] No private data visible (emails, tokens, IPs, customer names) in screen recordings — blur it

Sound
- [ ] Dialogue intelligible over music everywhere (listen on phone speaker and headphones)
- [ ] No clicks at cuts, no abrupt music end, music changes on bars
- [ ] Loudness/true peak at target (QC), no distortion
- [ ] Music licence OK for the platform (Shorts > 1 min + Content ID claim = blocked)

Delivery
- [ ] Right size/fps/codec per destination (QC profile PASS for each file)
- [ ] File names with variant/destination/version; nothing overwritten
- [ ] Extras: thumbnail (1280×720 YouTube, ≥ 1080 wide), .srt captions, chapters (YouTube: first at 0:00, ≥ 3 chapters, ≥ 10 s each), description/CTA text
- [ ] Summary to the user: files + durations + sizes + QC verdicts + anything not checked
