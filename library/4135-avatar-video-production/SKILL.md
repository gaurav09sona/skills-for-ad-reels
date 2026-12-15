---
name: avatar-video-production
description: Turn a written script into a finished, edited 9:16 avatar video. Steps are HeyGen avatar generation (in ego-lite), Google Flow B-roll, then a DaVinci Resolve edit with captions, cutaways, levels, color and export. Status is tracked on the pipeline dashboard throughout. Use whenever the user uploads a scripts PDF, asks to produce, render, or re-edit a script or video in the avatar-video-pipeline project, says "run the next script" or "process the pending ones", or gives feedback on one of these videos.
---

# Avatar video production

Project root: the repo checkout (written as `$P` below).

**Before anything else, read `$P/memory/preferences.md`.** It overrides every default
in this file. If the two disagree, the preferences file wins, and you then fix this
file to match.

```
scripts/incoming_pdfs/   uploaded PDFs              videos/heygen_raw/  NNN-slug.mp4
scripts/extracted/       NNN-slug.txt (one each)    videos/broll/       NNN-slug/bNN-<what>.mp4
resolve/projects/        NNN-slug.drp backups       videos/final/       NNN-slug.mp4
resolve/work/NNN-slug/   captions, transcripts      data/scripts.json   tracker (source of truth)
dashboard/index.html     open in a browser          memory/preferences.md
```

Tracker CLI (always use it, never hand-edit the JSON):
`$P/.venv/bin/python $P/tools/pipeline.py {extract|split|add|status|list|show}`

Stages: `pending → avatar → broll → editing → done`. Update the stage **after each step
finishes and is verified**, never before.

---

## 0. Ingest a scripts PDF

1. `pipeline.py extract <pdf>` copies the PDF into `incoming_pdfs/` and writes the full text
   with `===== PAGE n =====` markers. If it warns that little text was found, the PDF is a
   scan: OCR it before continuing (ask the user).
2. Read the extracted text and work out how scripts are separated (numbered headings,
   "Title:", one per page, horizontal rules...). `pipeline.py split <pdf> [--pattern RE]`
   proposes a split for heading-based layouts. Check the count and each boundary against
   the text yourself.
   **Direct-response ad PDFs** ("N. Title" + HOOK/PROBLEM/SOLUTION/PROOF/CTA, KEYWORD,
   VISUAL DIRECTION, ON-SCREEN TEXT): `python3 tools/parse_ad_scripts.py <extracted.txt> <out.json> ["<running header> | "]`
   does the whole split. It keeps the spoken text only, and stores the keyword, visual
   direction and on-screen text in each script's `meta`. Use the visual direction as the
   B-roll brief.
3. Write `[{"title": ..., "text": ...}]` to a scratch JSON file and run
   `pipeline.py add <file> --source <pdf name>`.
   - `text` is **only what the avatar says**. Remove headings, page numbers, and stage
     directions like "[show chart]" or "(B-ROLL: ...)". Record any directions in the
     script's notes (`status <id> pending --note ...`), because they are B-roll hints.
   - Keep the wording exactly as written. Do not edit the scripts.
   - Title: use the script's own title. If it has none, use a short descriptive one.
4. Tell the user how many scripts were added, list their titles and estimated lengths,
   and flag anything ambiguous (possible merged or split scripts, very long scripts).

## 0b. Preflight the script (required before any HeyGen generation)

Run the **script-preflight** skill: `tools/preflight/lint_script.py` writes the TTS-safe delivery copy
(e.g. `$1.5 million` → `1.5 million dollars`, which HeyGen otherwise reads as "one point five dollars
million"). Optionally audition it with `tools/preflight/audition.py` (macOS `say`). After generating, run
`tools/preflight/verify_take.py <take> <delivery.txt>` and don't edit a take that fails.

## 1. Avatar video (HeyGen, in ego-lite)

Use the `ego-browser` skill. Keep a single TaskSpace for the whole batch and reuse it.
If HeyGen asks for sign-in, captcha, or 2FA, `handOff()` and ask the user. Never enter
credentials yourself.

1. Go to `https://app.heygen.com/home/photo-to-video` (Create → **Single scene**,
   Presenter / Avatar V).
2. **Look:** hover the avatar thumbnail and click **Switch look** (≈520,335; it only
   appears on hover, and a `text=` click on it can misfire). Choose My Avatars → <AVATAR>, then
   scroll the grid with the mouse wheel over it, hover the look and click its centre
   ("Choose look"). Use `pipeline.py looks` to pick the least recently used look from the
   **vertical** pool in preferences.md. Landscape looks come back letterboxed between white
   bars inside the 1080×1920 file. Never use an excluded look.
   **2026-10-12:** follow the look rotation in preferences.md (a different Photo Avatar look per
   video). On close-up or podcast framings pass `--hook-y 0.6` to `build_video.py`, because 0.47
   covers the mouth there. `heygen_single.sh` now switches 720p → 1080p itself.
3. **Voice** is set to the avatar's default voice (<VOICE>) automatically when one of its looks
   is chosen. Confirm the voice chip reads <VOICE>.
4. **Format:** the phone icon (portrait) and **1080p**. The resolution resets to 720p on
   reload, so set it every time.
5. **Script:** never paste the raw script: unpunctuated text reads flat, and questions don't
   sound like questions. Write `scripts/extracted/NNN-slug.delivery.txt` with the
   same words (check: normalised word lists are identical) and punctuation tuned for the voice:
   - **Put the opening question in its own paragraph and end it with "??".** Then "You may
     not!" or whatever answers it, in the next paragraph. Measured on #1: alone, "?" rose
     +33% and "??" +43%, but run into the next sentence it *fell* (−25 to −41%) and sounded
     like a statement. Avoid "…" inside a question; it breaks the rising contour.
   - "!" for energy on claims and the CTA, commas for breath. Keep "…" for a beat between
     sentences only.
   - Custom motion (beta, "More expressive" on): "Energetic, confident and conversational.
     Raise eyebrows and lean in slightly while asking the opening question…"
   `keyboard.paste()` it, read it back, check it's identical, then **Generate**.
   - **If any line still falls in context**, generate the question as its own short take (about
     5 credits) and splice it in front of the rest (user-approved, 2026-10-07).
   **Afterwards check intonation:** `tools/edit/question_pitch.py <take.mp4> <s before the
   question ends>` must say RISING. If not, test one-line variants (about 5 credits each)
   before regenerating the full take.
6. Wait for rendering (about 10 min for a 60 s script; it costs about 50 credits).
   Poll the "RECENTS" sidebar text (`Avatar Video\n72%`) every 30 s. It updates live,
   so **never reload the page in a poll loop**: a background reload resets whatever you
   are setting up in the same tab. Capture `ego-browser` output with `2>&1`, because
   `console.log` goes to stderr. Make sure the loop exits on done and that you stop it.
7. **Download:** open the video (first `a[href^="/videos/"]`) → **Download** → Advanced
   Settings → Resolution **1080p** → Download, with `waitForEvent("download")` armed and
   `saveAs($P/videos/heygen_raw/NNN-slug.mp4)`. The page's `<video>` src is only a 720p
   proxy. Sometimes HeyGen shows two versions ("Which video do you prefer?"). Compare them
   and keep the better one.
8. **Verify:** 1080×1920, 25 fps, audio present, about 62 s for 142 words. Run
   `cropdetect` on it, which must return `crop=1080:1920:0:0`: anything else means
   letterboxing. Look at a decoded frame, too.
9. `pipeline.py status <id> avatar --avatar videos/heygen_raw/NNN-slug.mp4 --look "<look name>"`

## 2. B-roll: real stock footage (Pexels), following the style guide

**Source:** real stock footage only (2026-10-07: AI B-roll showed visible artefacts in hands,
cards, keys and papers). Pexels: free for commercial use, no attribution. Google Flow (notes further down)
is a last resort, only for shots stock can't cover, and only wide/environmental shots with
no hands, papers, cards or keys.

**Plan from the style guide first** (`memory/preferences.md` → Style guide):
map the transcript onto Hook → Problem → Solution → Proof → CTA, follow the script's
VISUAL DIRECTION section by section, and within each section give a cutaway to the phrase
it literally shows. The hook and CTA stay on the avatar. Use the per-section visual lists in
preferences.md. Proof: real operations footage. No brands or logos.

**Find:** in the ego-lite space, go to
`https://www.pexels.com/search/videos/<query>/?orientation=portrait` (drop orientation to also
get 4K landscape you can crop). From `a[href^="/video/"]` collect the id (the trailing number),
the slug and the poster `<img>`. Download the posters and tile them per shot
(`ffmpeg … hstack`) to choose by eye. Write `W/broll_plan.json` with `file:
"stock/pN-<desc>-pexels-<id>.mp4"`, `line`/`until` (phrase) and `srcStartSec` (the best
moment, chosen from a 2 s contact sheet of the clip).

**Download:** `curl -sSL -A "Mozilla/5.0" -o <file> https://www.pexels.com/download/video/<id>/`
(returns the full-res MP4; check that `file` says ISO Media). Keep the Pexels id in the filename.

### Fallback: Google Flow (AI)

Flow: `https://flow.google.com` (signed in, Ultra plan) in the same ego-lite TaskSpace. Use one Flow
project per script, named `NNN-slug`.

**Plan phrase by phrase (feedback 2026-10-07: B-roll has to match what the avatar is
saying at that moment).** Transcribe first (step 3b), list the phrases with timeline times, and
give a cutaway to each phrase that names something you can *show*. The clip must literally
depict the noun or action in that phrase: "sign up online" → hands typing into a form on a
laptop, "your first order" → a parcel handed over at a door, "the team" → people around a
table, "the numbers" → a spreadsheet on screen. Generic theme shots ("an office") are not enough.
- Each cutaway runs from the phrase's first word to its last (about 1.5–3 s). Back-to-back
  phrases become back-to-back cutaways. The hook (first 3 s) and the CTA stay on the avatar.
- Reuse clips already made for this script only where they literally match a phrase.
  Generate the rest.
- Respect the PDF's compliance notes (e.g. no guaranteed-results imagery, no third-party
  branding).

Write `resolve/work/NNN-slug/broll_plan.json`:
`[{"n":1, "line":"<first words of phrase>", "until":"<last words of phrase>", "file":"<clip file>", "prompt":"..."}]`
`place_broll.py` turns `line`/`until` into exact word-timed spans.

**Prompt pattern. Always add: "The footage itself fills the entire vertical frame edge to
edge: NOT a screen recording, no phone frame or bezel, no app interface, no letterbox bars."**
**Never write "smartphone" or "iPhone" in a prompt.** Flow draws the phone literally (a notch, a camera UI, a bezel); on #1 this happened 4 times out of 4 for one shot. `cropdetect` does not catch the mockup, so look at the contact sheet.
**It must also match the avatar's phone footage (feedback 2026-10-07: cinematic
stock-style B-roll clashed with the casual look of the takes):**
*"Vertical 9:16 full-frame VIDEO in a casual handheld real-life style, as if filmed by a
bystander standing nearby, natural daylight, everyday look, slight natural camera shake, true-to-life colors, deep focus, NOT cinematic,
no film look, no dramatic lighting, no slow motion. [scene: ordinary people (not the avatar)
in the business's real setting doing the thing in the line]. No text, no logos, no captions, no
watermarks on screen."*
Avoid night or moody interiors, glossy corporate exteriors and golden-hour hero shots.

Settings (the chip by the prompt box): Video · Ingredients · **9:16** · model **Veo 3.1 -
Fast** · 8s · **x2**. That is 720×1280, 24 fps, 20 credits per prompt. Two variants let you pick the
one that best matches the avatar footage. Open the settings with a mouse click on the chip at
≈(920,793), then x2 at ≈(813,703). Click the prompt box at
≈(700,747), `keyboard.paste()` the prompt, then click `button[aria-label="Start generation"]`.
All prompts can be queued at once, and they take about 3 min. The grid shows the newest
clip on the left. To download, hover a tile so its `<video>` loads, then
`page.fetch(src, {saveAs})`.

Review each result:
- It must be **moving footage**. Check that `ffprobe nb_frames` is ≫ 1. A single frame
  means it came back as an image, so regenerate.
- There must be no garbled on-screen text, warped hands or faces, or watermark-like
  artefacts. Regenerate up to 2× and then simplify the prompt.
- It must show what the business actually is. Vehicle and equipment prompts drift to the
  most common type (ask for a small delivery van and you can get an articulated lorry): name
  the exact type and say what it is NOT. Ask for unbranded vehicles, because emblems slip through.
- **Aspect ratio:** a stock clip that isn't exactly 9:16 (e.g. 2160×4096, 1440×2732) is fitted with side strips,
  and V1 shows through them, so the border check can't see it (user caught it on #17). `place_broll.py` now
  zooms to fill; check any hand-placed clip the same way.
- Make a contact sheet of every candidate with an avatar row on top (`fps=0.5,tile=4x1`, then
  `vstack`) and pick the ones whose look matches the avatar. Generations can fail ("Failed…
  not charged"); retry those.
- **Give every new or replacement clip a filename that has never been used.** Resolve
  caches media by path, so reusing a name silently keeps the old clip in the edit.
- Bars baked into a clip are fine: `place_broll.py` detects them and zooms that clip to fill.

Flow groups re-runs as versions of one clip. After downloading, confirm you saved the
version you approved. Save to `videos/broll/NNN-slug/bNN-<short-desc>.mp4`. Never reuse
a clip across scripts.

`pipeline.py status <id> broll --broll videos/broll/NNN-slug/b01-....mp4 ...`

## 3. Edit (DaVinci Resolve via MCP)

Call `get_whats_new` once per session. All helpers are in `$P/tools/edit/` (some are
adapted from the `interview-reels` skill, whose guardrails apply). `W = resolve/work/NNN-slug`.

**a. Project.** `CreateProject("NNN-slug")`, then `SetSetting` timelineResolutionWidth/
Height 1080/1920 and timelineFrameRate 30. Playback frame rate can't be set by script
and doesn't affect renders.

**b. Transcribe.** Preferred and reliable: `python3 tools/edit/whisper_transcript.py <avatar> W/transcript.json`
(whisper.cpp large-v3-turbo, about 3 s, same JSON shape as Resolve's). Resolve's own transcription
stalled ("pending" forever) twice on #1. If you use Resolve: Import the avatar into bin `Avatar`, then `clip.TranscribeAudio(False)`
and `GetTranscription()`. If it returns None or `TranscribeAudio` returns False,
`ClearTranscription()` and call it again, which then returns immediately. Write
`{clip, fps, startTC, frames, segments}` to `W/transcript.json` (use `run_script_unsafe`
for file access).

**Two-take splice (the opening question generated alone; see step 1).** Join with ffmpeg
trim+concat at the pause *after* the question. Find it from the transcript, not from silence
alone, because "…" pauses inside a line also show up as silence. Then convert the result to
**ProRes** (`-c:v prores_ks -profile:v 3`) before importing: Resolve failed to decode the
x264 splice partway through a render. If a render job says Failed, read
`GetRenderJobStatus(job)["Error"]` and never use the partial file.

**a2. Background flow (rotoscope).** The script's VISUAL DIRECTION is a stage list
("Office exterior → product on a laptop → customer footage → direct-to-camera CTA"). Put each stage
*behind the avatar*:
1. Mattes: `tools/edit/person_matte <avatar.mov> W/matte accurate` (Apple Vision; build it once
   with `swiftc -O tools/edit/person_matte.swift -o tools/edit/person_matte`). About 78 s for 62 s.
2. Plates: steady, people-free Pexels shots, one per stage (`videos/broll/NNN-slug/backgrounds/`).
   Portrait 4K is best; landscape works too (`crop_x`).
3. Sections in **source** seconds, starting on the cut at the first word of Solution / Proof / CTA
   (from spec.json, so the switch hides inside an existing jump cut). The last stage,
   "direct-to-camera", stays `"bg": null` (the avatar's real background).
4. `python3 tools/edit/composite_bg.py <avatar.mov> W/matte W/bg_sections.json videos/heygen_raw/NNN-slug_bgswap.mov`
   The matte is smoothed over 3 frames, eroded 2 px (no dark fringe on the white cap) and
   feathered; plates get blur 4–6 and zoom 1.05–1.15 for a phone-portrait depth look. Check a
   zoomed crop of the head edge. Use the `_bgswap.mov` as job.json `"avatar"`, and add a snap SFX
   on each background change. Keep cutaways to the 3–4 phrases that need a literal picture.
5. **If the take's own background shows a real brand** (e.g. a shop sign), replace that section with
   an unbranded plate. Don't use `blur_self`: blurring the avatar's own frame leaves a glow round the
   outline, and a big sign stays readable even at sigma 20 (tried on the take-26 edit).

**c. Build the plan (local scripts):**
```
python3 tools/edit/fix_words.py   W/transcript.json scripts/extracted/NNN-slug.txt W/transcript_fixed.json
python3 tools/edit/cutlist.py     W/transcript_fixed.json W/spec.json          # --gap 0.4 --handle 0.1
python3 tools/edit/place_broll.py W/spec.json W/broll_plan.json videos/broll/NNN-slug W/broll_place.json
```
- `fix_words` takes spelling, casing and numbers from the script ("PRICING", "5-Step",
  "3 PM"). It must report **0 unresolved**; otherwise read what's listed and decide.
- `cutlist` removes pauses longer than 0.4 s. It also splits at sentence ends once a
  shot reaches 4 s, without removing time, so the zoom can alternate. HeyGen pacing is
  already tight (62.1 s → 60.2 s on #1).
- `place_broll` puts each cutaway on its line, keeps it out of the first 3 s and the
  last 2 s, snaps it to a cut within 0.5 s, and sets a fill zoom for clips with bars.

**d. Captions** (baked; Fusion Text+ through the API renders blank):
```
# W/transcripts_for_caps.json = {<clip>: {fps, startTC, segments}} from transcript_fixed.json
node tools/edit/build_caption_states.js W/transcripts_for_caps.json W/spec.json W/caps.json
tools/edit/render_captions.sh <ego space id> W/caps.json W/caption_png "#FFD21E" 1560   # y=1560: below the face (1382 covered it)
tools/edit/captions_to_prores.sh W/caps.json W/caption_png W/captions.mov <spec.frames>
```
Print the phrases and read them. Phrases never end on a "leaning" word (a, the, to,
numbers). `render_captions.sh` draws in a fresh blank tab of the ego space.

**e. Timeline.** Write `W/job.json` (`name, avatar, spec, broll_place, captions,
punch_in: 1.12, cdl_avatar, fps: 30`). Make a copy of `tools/edit/resolve_build.py` with
`WORK = "<W>"` and run it with `run_script_unsafe` (`exec(open(...).read())`). It builds a
new `NNN-slug vN` timeline:
- V1: the avatar segments, with video and audio together, a 1.12 punch-in on every
  other shot, and a light CDL (slope 1.02, power 0.97, saturation 1.08).
- V2: the B-roll, video only.
- V3: the caption ProRes.

The builder places B-roll on whole timeline frames, snaps edges within 3 frames of a real V1
cut, re-places clips that Resolve's rate conversion lands short, and reports `slivers` (must
be `[]`). If you check by hand, every cutaway must end on a cut or ≥ 15 frames clear (`run_script`):
```python
tl = project.GetCurrentTimeline(); st = tl.GetStartFrame()
cuts = [0] + [it.GetEnd() - st for it in tl.GetItemListInTrack("video", 1)]
for it in tl.GetItemListInTrack("video", 2):
    for edge in (it.GetStart() - st, it.GetEnd() - st):
        gap = min(abs(c - edge) for c in cuts); assert gap == 0 or gap >= 15, (it.GetName(), edge, gap)
```
V1 can come out 1–3 frames shorter than spec because of 25→30 fps rounding.
If the builder reports slivers: snap a cutaway's start onto the nearby V1 cut. For a 1-frame gap
between two cutaways, place the first at its cut and start the second one frame earlier.
Resolve refuses to stretch a clip into its neighbour (AppendToTimeline returns None).
**Same avatar as a user take:** open that video → "New revision in AI Studio", select all in the
script box, paste the delivery copy, Generate → title → Submit. This reuses the exact look and
voice (used for #2).

**e2. Hook title + outro card.** Style guide: the hook lands in the first 3 s, so there is **no
intro card**. Instead, `cards.json` `"hook"` (or `"intro"`) lines → `render_cards.sh` writes
`hook.png` → `tools/edit/make_hook.sh W/cards/hook.png W/cards/hook.mov 3.0` → `"hook"` in
job.json (laid on V4 over the avatar's first 3 s, upper third, clear of the face). Leave `"intro"` out
of job.json.

Previous card notes (the outro is still used): Put the hook (the script's ON-SCREEN TEXT, split into 2–3
lines) and the CTA (`COMMENT <KEYWORD>` + <OFFER> + when) in `W/cards.json`, then:
```
tools/edit/render_cards.sh <ego space id> W/cards.json W/cards     # text layers (PNG)
tools/edit/make_cards.sh videos/heygen_raw/NNN-slug.mp4 W/cards W/cards   # intro.mov 2.0s, outro.mov 2.5s
```
Add `"intro"`/`"outro"` to job.json. The builder puts them on V1 and offsets the B-roll and
captions by the intro's length. It also trims the captions so they can't spill onto the outro.

**e3. Grade (warm & punchy, avatar + B-roll):** `cdl_avatar` = `cdl_broll` =
`{"Slope":"1.14 1.09 1.01","Offset":"-0.052 -0.050 -0.040","Power":"0.98 0.98 0.98","Saturation":"1.20"}`.
Check it by comparing before/after frames: the blue average should drop, the luma spread
should rise, and highlights shouldn't fall. A slope/power-only CDL just darkens the image.
To retime or replace one clip, edit the timeline in place. **Don't delete timelines by
script:** `DeleteTimelines([vN])` also removed the other version on #1.

**f. Render.** Make a copy of `tools/edit/resolve_render.py` with `OUT = (W, "resolve_master")`
and run it. It renders H.264 MP4 1080×1920 30 fps at 16 Mbps with AAC 48 kHz, limited to
V1's extent so overhanging caption frames can't add black at the end. It takes about
10 s. Poll `GetRenderJobStatus`.

**g. SFX → music → loudness:**
```
tools/edit/make_sfx_clean.sh W/audio/sfx_clean ;  # snap hit ding tap pluck swell. Pluck on cutaways, swell 1.5 s before the CTA; node tools/edit/make_bed.js W/audio/bed.wav <len+10> G 104
# NO whooshes/noise sweeps (they read as wind noise). Cue sheet (timeline s incl. intro):
#   hit 0.05 -12 | snap <intro_end> -18 | snap <start of each B-roll run> -20 | tap <cuts inside a run> -22 |
#   snap <outro_start> -18 | ding <outro_start+0.25> -13
node tools/edit/mix_sfx.js W/audio/sfx_cues.txt W/audio/sfx_clean W/resolve_master.mp4 W/audio/with_sfx.mov
tools/edit/add_music_bed.sh W/audio/with_sfx.mov W/audio/bed.wav W/audio/with_bed.mov -14 1.5
tools/edit/finish_audio.sh W/audio/with_bed.mov videos/final/NNN-slug.mp4
```
The bed at −14 relative lifts the quiet gaps by about 4 dB with no speech drift. At −22 it
was inaudible. `finish_audio.sh`
does a two-pass loudnorm to −14 LUFS with true peak −1. HeyGen arrives at about −18 LUFS
with −3 dB peaks, so plain gain in Resolve would clip. Keep B-roll audio off, never use
`SetFades`, and add music only if preferences.md says to.

**h. Backup.** `SaveProject()` and then `ExportProject(name, resolve/projects/NNN-slug.drp, False)`.
Delete any test or dry-run timelines and clips first.

## 4. Verify, then mark done

`tools/edit/verify_reel.sh videos/final/NNN-slug.mp4` checks resolution, black borders,
peaks, and quiet passages. Dark B-roll (a night kitchen) can trip the border check, so
look at the flagged frame before acting on it. Also:
- Pull a contact sheet across the whole video (every 1 s), including the avatar-only
  stretches.
- The duration should be the raw avatar length minus the removed silences, ± 1 s.
- Captions must match the script text word for word.

Report measured numbers, not "looks good", and give the file path. Then
`pipeline.py status <id> done --output videos/final/NNN-slug.mp4`.

## 5. Feedback loop

When the user comments on a video or a preference ("captions too big", "use more B-roll",
"different voice"):
1. Update the matching line in `memory/preferences.md` and mark it **[confirmed]**.
2. Update the matching step in this SKILL.md so the procedure itself reflects it,
   not only the preferences file.
3. Add a dated line to the Feedback Log in preferences.md:
   `YYYY-MM-DD — script #N — feedback → what changed`.
4. Ask whether to re-edit videos already finished, rather than assuming either way.

## Batch runner (2026-10-11)
1. `HEYGEN_AVATAR=<AVATAR> HEYGEN_VOICE=<VOICE> tools/heygen_single.sh <space> <look-id> <delivery.txt>`: generate with a given look id (it checks the look, voice, 1080p and text).
2. `tools/pexels_search.py <space> queries.json outdir`: candidate contact sheets; skips ids in `assets/used_pexels_ids.txt`.
3. `tools/preflight/verify_take.py` on each take. If the CTA question is flat, generate that one line in the same look.
4. `tools/build_video.py NNN take.mp4 --broll plan.json [--cta-splice line.mp4] [--bg-sections bg.json] [--brand … --offer "…|…" --when …]`: all local prep (the brand/offer/when also read `BRAND`, `OFFER`, `OFFER_WHEN`).
5. Resolve MCP: `WORK="…/resolve/work/NNN-slug"; exec(open("tools/edit/resolve_full.py").read())`: build, sliver fix, render.
6. `tools/finish_video.py NNN --key G --bpm 104`: SFX, music bed (vary the key/bpm per video), −14 LUFS, checks.
Afterwards add the new pexels ids to `assets/used_pexels_ids.txt`.

## Helpers added for batch runs
- `tools/heygen_revision.sh <space> <source-video-id> <script.txt> <title>`: a new take with the exact avatar/voice
  of an existing video (AI Studio revision). It checks the text went in word for word. Note each look's source
  take as `<VIDEO_ID>` in preferences.md. (The title field isn't always found; identify takes by order and
  transcript.)
- `tools/heygen_download.sh <space> <video-id> <out.mp4>`: 1080p download through the dialog.
- `tools/edit/resolve_fix_broll.py` (exec in run_script_unsafe after building): re-lays cutaway runs end to end
  and snaps them onto cuts. If one edge is still 1 frame off, shift that clip's record start by ±1 frame. Rate
  rounding means some lengths can't land exactly.
- CTA questions often come out flat in context. One CTA line shared across a campaign (#16 and #17) can be
  generated once and spliced into each take (replace from the gap before the question to the gap after it).

## Variant: motion graphics instead of B-roll

The avatar stays on screen the whole time (background flow kept); phrases get animated graphics.
- **Assets:** `$ASSETS`, a local copy of the licensed asset packs (copy them off an external drive with an app that
  has Full Disk Access, such as Terminal.app; this session and Resolve's renderer may not read the drive directly). Useful: `EMOJIS - Lumo Team`
  (3D emoji PNGs), `3D Assets/*ani.mov` (alpha qtrle: key, money, laptop...), `Doodle FX Pack` (ProRes 4444 line
  art; #72 chevron sign, #87 calendar, #92 magnifier), `Sound Effects/{Hits,Camera Flash,Digital computer,Risers}`.
  `Animated Icons/*.mp4` have **black backgrounds, not alpha**; avoid them or key them out.
- **Cards:** `tools/edit/mg_cards.sh <space> cards.json outdir` draws pill / chip / stat / stamp / footnote PNGs
  with an emoji slot.
- **Plan + compose:** a word-timed plan (see `resolve/work/002-mg/make_plan.py`), then
  `tools/edit/mg_compose.py plan.json mg_track.mov <dur>`, which writes one alpha ProRes track with pop/rise
  animation, tint and shadows. Keep graphics between y≈700 and 1300: clear of the face and above the captions
  (y 1560). Put mg_track.mov on V2, set job.json `broll_place` to `[]`, and put one SFX cue on each graphic.

## Credits

HeyGen Pro gives 2,000 credits a month, and a 60 s Avatar V take costs about 50. When credits
run out, Generate opens an "Upgrade" dialog instead of rendering. **Never click Upgrade or buy
credits**; close it and tell the user. Reuse existing takes where possible.

## Batch rhythm

Process the queue in order (`pipeline.py list`). HeyGen and Flow renders are slow, so
overlap them: submit the avatar for script N+1 while editing script N. Keep the
dashboard current at every transition so the user can follow along. Stop and ask when
the user has to act, for example on a login, credits running out, or a content
question.
