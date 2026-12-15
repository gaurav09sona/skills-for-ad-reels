---
name: voiceover-to-short
description: Turn one attached voiceover (WAV/MP3/M4A) into two finished, QC-passed vertical Shorts - a voice-only master delivered first, then a music master. Use whenever the user supplies narration and expects the whole job end to end: topic identification, Roman-Hinglish word-timed captions, authorized footage sourcing, semantic shot matching with no repeated clips, the locked 1080x1920 layout, restrained audio mastering, rendering and measured QC. Works from Claude Code, Codex, Antigravity or any agent with a shell. Never reuse another agent's run artifacts.
---

# Voiceover to Short

The user attaches one voiceover and names this skill. That is the whole brief.
Everything else - topic, facts, footage, edit, captions, mix - you derive yourself.

Produce the deliverable, not a plan. Do not stop to ask what the video is about.

## The delivery contract

Two files, both 1080x1920, 60 fps, H.264/AAC, exact frame count, 12/12 QC PASS.

1. **`out/final.mp4` — voice only. Hand this over the moment it passes QC.**
   Do not start the music build first, and do not sit on v1 until v2 is done.
   The user watches v1 while v2 renders.
2. **`out/final_v2_music.mp4` — the same picture plus the entry bass hit, its
   synced visual punch, the SFX opener and the score bed.** Deliver after.

Never overwrite either file on a rerun. Never upload or publish - the user does that.

Give progress in Hinglish at roughly `0, 10, 25, 40, 55, 70, 85, 95, 100%`, naming
the artifact just finished and the next gate. Never invent a time estimate. During
downloads, indexing and rendering, say something at least once a minute.

## Pick your model first

This skill is deliberately agent-agnostic - it is shell scripts plus a Remotion
project, so any agent with Python, FFmpeg, Node and yt-dlp can run it. But the
hard part is not the shell: it is deciding, 36 times in a row, whether the thing
on screen is really the thing being said. That needs a top-tier reasoning model.

| Agent | Model | Effort / thinking | Notes |
|---|---|---|---|
| **Claude Code** | `claude-opus-5` | high, or max for the shot-matching phase | Reference implementation. Reads contact sheets directly, which is what makes phases 4-6 fast. |
| **Codex CLI / Codex Desktop** | GPT-5.x Codex, the strongest available | `reasoning_effort: high` (xhigh for phases 3-6) | Use the workspace dependency locator for the bundled Python. Reject the restricted Remotion FFmpeg if filters are missing. |
| **Antigravity** | Gemini 3 Pro (strongest available) | high thinking | Needs image reading enabled - the contact-sheet review in phases 4-6 is not optional. |
| any other | strongest reasoning model with **vision** | maximum | Vision is a hard requirement, not a nicety. |

If a newer/stronger model exists than the ones named here, use it and update this
table. Do not run this skill on a small or fast-tier model: it will pick footage
that merely looks dramatic, and every semantic gate below will pass on a lie.

## Preflight

Resolve a full FFmpeg with `libx264` + `ffprobe`, plus `python`, `node`/`npm` and
`yt-dlp`. Probe capabilities before creating media. If sandbox policy blocks a
binary, request the minimum scoped approval once; if it is refused, stop at
preflight and name the exact executable needed. Do not fake the pipeline and do
not reach into another agent's folder.

Python needs `numpy`, `scipy`, `opencv-python`, `faster-whisper`.

## Bootstrap an isolated run

```bash
python "$SKILL_ROOT/scripts/bootstrap_project.py" "<voiceover>" --output "<workspace>/<topic>-<agent>-<YYYYMMDD>"
cp "$SKILL_ROOT"/scripts/*.py "<run>/scripts/"
cd "<run>" && npm install
```

One slugged directory per voiceover. The slug carries the agent name so parallel
runs never collide. Then work only inside it.

Frame count is authoritative: `ceil(duration_seconds * 60)`. Everything - the
composition, the precomposite, the QC gates - is checked against that one number.

## The pipeline

Percentages are the progress checkpoints, not a schedule.

### 1. Transcribe and prove coverage — 0-15%

```bash
python scripts/transcribe_chunked.py input/original_voiceover.wav work/asr_chunked.json large-v3 hi
python scripts/rms_profile.py input/original_voiceover.wav work/asr_chunked.json --report work/asr_coverage.json
```

`rms_profile.py` must PASS before you write a single caption. See trap 1.

### 2. Correct the transcript and page the captions — 15-25%

Copy `build_captions.template.py` to `scripts/build_captions.py` and fill in the
two run-specific lists. ASR gives timing, never wording. Correct every proper
noun against canonical sources. **Roman Hinglish only - Devanagari must never
reach the screen.** Pages break on meaning and breath, 5-6 words max, one line
each; the script prints per-page character counts so you can see a wrap coming.

**Withhold every named subject until it is named.** A must-show ledger says what
*has* to be on screen; it does not say what must *not* be. Record, for every
character the script names, the millisecond of their first mention, and treat
everything before it as a no-show window. Showing the boss in the hook because
the shot is spectacular throws away the only reveal the video has, and the
automated gates will not catch it - they check that footage is unique, clean and
correctly encoded, not that it arrived at the right moment.

Play the withheld stretch on the place, the aftermath, the opponent, or empty
weather. Then land the reveal on the exact caption page that carries the name,
and give that name its own page so it reads as a beat.


### 3. Identify the topic and build the must-show ledger — 25-40%

Work out the game, character and canon yourself from the transcript, then verify
against primary sources on the web. Write `work/spoken_beats.json`: one beat per
claim, each with the exact entity, action, object, a falsifiable
`visualRequirement`, `forbiddenSubstitutes` and a priority.

Record fact checks in `work/semantic_qc.json` as you go. If the narration
overstates something, say so in the report and back the line with an honest
visual - never fabricate a UI moment to make a claim look proven.

### 4. Source authorized footage at maximum quality — 40-55%

```bash
yt-dlp -f "315+bestaudio/315" --merge-output-format mkv -o "work/sources/src-<id>.%(ext)s" "<url>"
python scripts/make_manifest.py     # provenance + SHA-256 + probe geometry
```

Format 315 (4K60 VP9) first, 308 (1440p60) when 315 is unreasonably large.
Prefer clean cutscene-heavy captures; they need far less zoom than HUD-heavy
gameplay. Register every source before cutting from it.

### 5. Index sources hierarchically — 55-65%

```bash
python scripts/contact_sheet.py work/sources/src-a.mkv work/index/a_coarse.jpg --start 0 --end 540 --interval 8 --cols 8
python scripts/contact_sheet.py work/sources/src-a.mkv work/index/a_fine.jpg  --start 40 --end 60  --interval 1 --cols 6
```

Coarse pass across the whole file, then fine passes around candidates. **Look at
every sheet.** Never trust a title or thumbnail.

Then measure the HUD before choosing any crop: pull one full-res frame from each
source class, draw 80/84/88% gridlines on it, and write down where the health
bar, skill icons, in-game subtitles and uploader overlays actually sit. Guessing
a global zoom is how a health bar ends up in the delivered frame.

### 6. Lock the cut map — 65-75%

Copy `build_visual_map.template.py` to `scripts/build_visual_map.py`. Fill
`PRESETS` from the HUD measurements and `CUTS` from the ledger. Then:

```bash
python scripts/build_visual_map.py
python scripts/check_repeats.py     # -> qc/repeat-check.json, must PASS
python scripts/review_adjacent.py   # -> work/index/adjacent.jpg, look at it
python scripts/evidence.py mid && python scripts/evidence.py start && python scripts/evidence.py end
```

**At every cut, the image has to change - the subject, the shot size, or the
location.** Two moments from one continuous camera move are not a cut, they are a
jump: same character, same costume, same place, the frame just lurches. No hash
catches this (see trap 16), so `review_adjacent.py` renders the frames that
actually meet at each suspect cut, side by side, and you decide.

**Match the subject's state to what the line argues, not just their identity.**
A shot can show the right character and still be wrong: putting a boss on screen
wounded and disarmed, during the stretch of narration arguing he was untouchable,
undercuts the script even though the identity check passes. Ask of every cut not
only "is this the right character" but "is this the right version of them for
this sentence".

Review all three evidence sheets at phone scale. Reject a cut when the named
subject is absent, the crop pushed it out, a HUD element survived, two cuts read
as the same shot, or a boundary frame lands on a title card you did not intend.
Fix the map and re-run - this loop is the job.

Two things worth doing while the map is still cheap to change:

- **Put every cut boundary on a word edge** from `work/asr_chunked.json`. A cut
  that lands mid-word reads as a mistake even when the picture is right, and
  aligning to edges lets you spend a cut on an exact word - a crowd arriving on
  "solo", a frame dividing on "ya". Make the map builder *fail* on a boundary that
  is not an edge rather than trusting yourself to check.
- **Generate the ledger and the cut map from one table.** Kept separately, a beat
  can claim one requirement while the cut delivers another and nothing catches it.

Cadence is a real retention lever, not decoration: a 26-cut/2.69 s edit of a 70 s
narration re-cut to 46/1.52 s is a different video. But see traps 9-11 before
raising the count - more cuts means quadratically more lookalike pairs, and small
subjects that read fine at 26 cuts still have to read at thumbnail size.

### 7. Precompose and master the voice — 75-80%

```bash
python scripts/build_background.py
python scripts/check_black.py public/media/video/background_precomposed.mp4 --report qc/black.json
python scripts/master_audio.py voice input/original_voiceover.wav public/media/audio/voiceover_mastered.wav
```

Confirm the precomposite reports exactly the expected frame count, and that
`check_black.py` passes. The delivered QC runs the same detector, but finding a
black stretch there costs a full re-render; finding it here costs one cut.

### 8. Render and deliver v1 — 80-90%

```bash
npm run lint && npm run render
python scripts/master_audio.py final out/final-render.mp4 out/final.mp4 <frames>
python scripts/qc_short.py out/final.mp4 --expected-frames <frames> --expected-duration-ms <ms> --report out/qc-report.json
python scripts/check_gameplay_rect.py out/final.mp4 public/media/video/background_precomposed.mp4 --report qc/gameplay-rect.json
mv out/final-render.mp4 out/intermediates/final-render-v1.mp4
```

**Hand `out/final.mp4` to the user now**, with its numbers. Then continue.

### 9. Build and deliver v2 — 90-100%

```bash
ffmpeg -i shared-assets/audio/bass_hit.wav -ar 48000 -ac 2 -c:a pcm_s16le -y public/media/audio/bass_hit.wav
ffmpeg -ss 0.83 -to 2.35 -i shared-assets/audio/anime_sound_effects.mp3 -af "afade=t=out:st=1.32:d=0.20" -ar 48000 -ac 2 -c:a pcm_s16le -y public/media/audio/entry_sfx.wav
ffmpeg -ss 52 -t <dur+1> -i shared-assets/audio/celestial_symphony_bgm.mp3 -ar 48000 -ac 2 -c:a pcm_s16le -y public/media/audio/score.wav

cp work/project.v2.json src/data/project.json      # switches on bass / SFX / score
npm run render
python scripts/master_audio.py final out/final-render.mp4 out/final_v2_music.mp4 <frames>
python scripts/qc_short.py out/final_v2_music.mp4 --expected-frames <frames> --expected-duration-ms <ms> --report out/qc-report-v2.json
python scripts/check_gameplay_rect.py out/final_v2_music.mp4 public/media/video/background_precomposed.mp4 --skip-before 16 --report qc/gameplay-rect-v2.json
python scripts/speech_band.py out/final.mp4 out/final_v2_music.mp4 --report qc/speech-band.json
```

The composition only draws the entry punch when `bassPath` is set, so v1 has no
unexplained flash and v2's punch lands exactly on the hit.

### 10. Clean up and report

**Only after the user says the cut is final**, delete `work/sources/`,
`input/sources/`, `build/cuts/`, `out/intermediates/` and any scratch frames.
Revisions are normal; a deleted source turns a two-shot change into a re-download. Keep the finals, the QC reports, the JSON evidence and the contact/
evidence sheets. Report both file paths, the measured numbers, the source-rights
position and any claim you had to soften.

## Hard gates - all must pass

| Gate | Tool | Threshold |
|---|---|---|
| ASR coverage | `rms_profile.py` | no voiced region without a word |
| No repeated clip | `check_repeats.py` | no shared source range **and** no pair under 26 differing dHash bits |
| Nothing over the gameplay rect | `check_gameplay_rect.py` | hot pixels <= 1%, worst row <= 20 levels |
| Technical delivery | `qc_short.py` | 12/12: 1080x1920, square pixels, constant 60 fps, progressive, h264/yuv420p, BT.709 tagged, AAC 48k stereo, exact frames, duration within 40 ms, -15..-13 LUFS, TP <= -1.0 dBTP, no black gap |
| Loop seam | `loop_seam.py` | last frame -> frame 0: mean \|dY\| <= 42, mean \|dC\| <= 34 |
| Music stays off the voice | `speech_band.py` | 300-3400 Hz moves by <= 0.5 dB |
| Semantic | human review of the evidence sheets | critical beats >= 0.90 confidence, others >= 0.80 |

Then run `collect_qc.py`. It reads each tool's own report file into one
`work/semantic_qc.json` and exits non-zero if any gate failed or any report is
missing, so the run summary cannot claim a PASS that was never measured.

Two helpers exist because their gates are slow to iterate against:

- `precheck_repeats.py` reproduces the perceptual half of the repeat gate straight
  off the scene functions, in seconds instead of a full regeneration. Pre-check
  only - the real gate still runs on the delivered file, and a margin under about
  4 bits is too close to call.
- `generate_*_visuals.py --jobs N` renders frames across processes. Use ordered
  `imap`, never `imap_unordered`.

## The traps that have actually bitten this pipeline

**1. Long-form Whisper silently drops speech.** It once collapsed 15 s of
narration into two words with no error. `transcribe_chunked.py` decodes 12 s
windows with 2 s overlap and keeps a word only when its midpoint lands in the
window's core. That is still not proof, so `rms_profile.py` builds an independent
20 ms RMS profile, derives the voiced threshold from the recording's own noise
floor and speech level, and fails if any voiced run has no ASR word over it.

**2. Remotion writes bt470bg / full range.** `remotion.config.ts` must set
`Config.setColorSpace("bt709")`, and the final pass re-tags primaries, transfer
and matrix with `-bsf:v h264_metadata=...` alongside `-c:v copy` so the metadata
is fixed without a second encode generation.

**3. Final gain from true peak instead of loudness.** The frame-0 bass hit peaks
near 0 dBTP. Gate the make-up gain on that and one transient sets the level for
the whole programme. Derive gain from measured integrated loudness and let the
limiter hold the ceiling - `master_audio.py final` already does this.

**4. A global crop zoom.** HUD sits at a different height in every capture.
Measure per source class; the reference run needed 1.16 for clean cutscenes and
1.50 for one uploader's gameplay.

**5. Frame-accurate comparisons across two encodes.** Seeking the same timestamp
in two files can land a frame apart, which in fast motion looks exactly like a
drawn overlay. `check_gameplay_rect.py` matches within +/-2 frames for this reason.

**6. `fps` after `trim`.** Some captures are 59.94, not 60. Resample to 60 fps
*before* trimming by frame index or the cut comes out short.

**7. Revealing a named character before the script names them.** Cost a whole
rebuild of the Erlang Shen short: the boss appeared at 3 s against a name spoken
at 20.7 s. Build a no-show window per named subject (see phase 3) and prove it
with a dense evidence sheet over just the pre-reveal cuts.

**8. Two `npm install` runs racing each other.** Corrupts `node_modules` -
webpack loses `./Entrypoint` and Remotion dies before the first frame. Delete
`node_modules` and install once.

**9. Raising the cut count multiplies lookalike risk quadratically.** 26 cuts is
325 pairs; 46 cuts is 1035. A re-cut that went 26 -> 46 tripped the repeat gate on
three pairs that were all "the same character, alone, centred, upright" at
17-23 bits. Fix them compositionally - scale, position, flip, tint, and which
device (ring / shaft / enso) each shot is allowed to own - and never by moving the
threshold. Run `precheck_repeats.py` *before* committing to a full generation.

**10. Crumpled figures at one height merge into a single black bar.** Fallen
soldiers or kings drawn at the same y read as one shape at phone size and identify
nobody, which is fatal when the shot exists to name them. Stagger the fall order
*and* separate them in height; keep some upright through the middle of the cut. A
shot whose job is naming an entity should show it standing.

**11. A figure that is small on the stage is invisible on a phone.** A 48 px
sparrow and an 84 px fish both vanished against a flat field. Small subjects need
roughly 2x the size that looks right on a desktop preview, plus a contrasting
band behind them. Check the contact sheet at thumbnail scale, not full size.

**12. Hold the last caption page to the composition end, not the last spoken
word.** Shorts loop, so a few frames of caption dropout land on the single
most-viewed frame and take the CTA with it.

**13. Validate the rectangle gate against real content, never a synthetic test
pattern.** `testsrc2` produces ~1.2 % hot pixels through one extra encode
generation and trips a gate whose limit is 1 %, purely from high-frequency
aliasing. Real graded content lands near 0.01 %.

**14. A summary that reads the wrong key is worse than no summary.** `qc_short.py`
writes `{"gates": {...}, "verdict": "PASS"}` and has no top-level `"pass"`, unlike
every other tool here. A collector that assumed otherwise reported FAIL against a
report that said PASS. Read each tool's actual schema.

**15. A cut running into the source's own fade to black.** Uploaders end their
videos with an outro fade, and scene transitions inside a capture go to black
too. A cut whose out-point crosses one fails the delivered `no black gap` gate
after the render is already paid for. Run `check_black.py` on the precomposite
before rendering, and prefer in-points measured well clear of a source's final
seconds.

**16. Two consecutive cuts taken from one continuous shot.** The perceptual
repeat gate cannot see this, and the numbers say so plainly: measured on a real
case, the pair a viewer rejected was 94 differing dHash bits apart, while seven
pairs in the same video that the viewer was happy with measured 79 to 116 bits.
Source-gap alone does not separate them either - the rejected pair was 0.8 s
apart, an accepted one 0.36 s. Only the eye settles it, so review
`work/index/adjacent.jpg` rather than trusting a threshold. Do not turn this into
a hard gate: one calibrated on those numbers fails videos that are fine.

**17. Deleting the sources before the user has signed off.** Cleanup is the last
step, not the step after delivery. Two small shot changes cost a 948 MB re-copy
because the source had already been removed. Keep `input/sources/` until the user
says the cut is final, then clean.

## Locked format

Full contract in [locked-format.md](references/locked-format.md). The parts that
are never negotiable: canvas `1080x1920` at 60 fps; gameplay rectangle exactly
`x=0 y=656 w=1080 h=608` with **nothing** drawn over it; header box at
`left=82 top=294`; captions centred below the gameplay, max width `930`, bottom
inset `300` px, one line per page, each word lit gold on its own spoken frame;
progress rail thin, just under the captions; no context tag.

Other references: [semantic-scene-mapping.md](references/semantic-scene-mapping.md),
[source-rights-and-research.md](references/source-rights-and-research.md),
[qc-gates.md](references/qc-gates.md),

[agent-runbook.md](references/agent-runbook.md).

## Isolation

One run directory per voiceover, named for the agent that built it. Never read,
copy or infer timings from a directory belonging to another agent's run - the
user compares them, so contaminating one destroys the comparison. Only cross that
line if the user explicitly asks for it in the current request.

## Improve this skill

This skill is meant to get better every run. When something goes wrong - a gate
you had to add, a threshold that was wrong, a trap that cost you an hour - write
the fix back into this directory before you finish: a new script, a new row in
the gates table, a new entry under the traps. Say in your final report what you
changed. A lesson learned and not written down here will be paid for again.

## Failure rules

- Exact footage or nothing. A visually exciting substitute for the named
  character, weapon, form or action is a hard failure.
- If a required visual does not exist in any authorized source, say so and ask
  for the source. Do not paper over it with generic B-roll.
- Never rewrite the narration to fix a meaning problem without explicit approval.
- Cropping a watermark does not create usage rights. Authorization and visual
  cleanliness are separate gates; record both in the manifest.
- Do not report 100% until every gate above has actually run and passed.
