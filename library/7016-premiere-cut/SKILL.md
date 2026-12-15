---
name: premiere-cut
description: Turn raw talking-head clips into ready-to-import Adobe Premiere timelines - silences removed, abandoned retakes removed, plus an accurate word-timed transcript that replaces Premiere's own speech-to-text. Use for "remove the silences", "cut the dead air", "delete the retakes", "transcribe these clips for Premiere", "make a timeline from these clips", or any phone/camera footage the user finishes editing in Premiere. Outputs .xml timelines and Adobe-spec transcript JSON, NOT a rendered video.
---

# /premiere-cut — Premiere timelines + transcripts from raw clips

Takes raw clips and gives Premiere three things it does badly or not at all:

1. **Silences removed** with real padding control (Premiere's transcript-based pause
   deletion leaves 100-200ms of room tone at every join and cannot go tighter).
2. **Abandoned retakes removed** — where the speaker flubs a line and says it again,
   keep the last attempt, cut the earlier ones.
3. **An accurate transcript** with word-level timing, in Adobe's own import format.

Everything is local and free. Output is `.xml` timelines you import; the original
media and the user's own sequences are never touched.

**Not this skill:** rendering a finished mp4, or burning captions into a video
(that is `/burn-captions`).

All helpers live in this skill's `scripts/` folder. In the commands below,
`$SKILL` means the path to this skill directory (for example
`.claude/skills/premiere-cut`).

---

## Where the work lives

Keep one editing workspace and put every shoot in its own dated folder:

- `footage/YYYY-MM-DD_slug/` — the raw clips, one folder per shoot
- `premiere-cut/YYYY-MM-DD_slug/` — everything this skill makes (XML, transcript,
  wav, cuts.json), same slug as its footage

Set `export EDIT_OUT=<workspace>/premiere-cut/YYYY-MM-DD_slug` before running the
cut helpers — they write their XML/cuts there when it is set — and run the
whisper/ffmpeg steps with that folder as cwd so every artifact lands in it.

- **Move the clip into its final folder FIRST, cut second.** A Premiere XML carries an
  absolute `<pathurl>` to the .mov. Cut in place and then move the media, and the
  sequence opens offline — you have to rewrite the path in every XML.
- **Never rename or re-move the .mov** for the same reason.

---

## Pre-Flight

```bash
command -v auto-editor || brew install auto-editor
command -v whisper-cli  || brew install whisper-cpp
command -v ffmpeg       || brew install ffmpeg
ls -l ~/.cache/whisper/ggml-large-v3-turbo.bin   # 1624555275 bytes exactly
```

Model download (huggingface drops connections — **verify bytes, never trust the
exit code**; curl exits 0 with a partial file):

```bash
mkdir -p ~/.cache/whisper && cd ~/.cache/whisper
want=$(curl -sIL https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin \
  | awk 'tolower($1)=="content-length:"{v=$2} END{gsub(/\r/,"",v); print v}')
until [ "$(stat -f%z ggml-large-v3-turbo.bin 2>/dev/null || echo 0)" -eq "$want" ]; do
  curl -sL -C - --connect-timeout 20 --max-time 900 \
    -o ggml-large-v3-turbo.bin \
    https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin
done
```

**Probe the footage before anything else.** Two properties decide everything downstream:

```bash
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height:stream_side_data=rotation -of default=nw=1 CLIP.mov
ffprobe -v error -show_entries stream=index,codec_type,codec_name -of default=nw=1 CLIP.mov
```

- **rotation ±90** → the display size is height×width. Phone clips are stored
  3840x2160 with rotation -90 and must become a **2160x3840** sequence or the picture
  arrives pillarboxed. `cut_silence_premiere.sh` reads this itself.
- **an `apple_apac` audio stream** → iPhone spatial audio, which auto-editor cannot
  decode (`Error! Decoder not found`). Always pin to `audio:stream=0`.

---

## Triage

| User wants | Run |
|---|---|
| just tighter cuts | Steps 1 + 2 + 3b (the blip sweep needs the transcript) |
| a correct transcript in Premiere | Steps 2 + 4 |
| retakes gone too | Steps 1-3b (needs the transcript first) |
| all of it | 1 → 2 → 3 → 3b → 4 |

---

## Execution

### 1. Silence removal → timeline

```bash
$SKILL/scripts/cut_silence_premiere.sh CLIP.mov [margin] [threshold]
```

- `margin` is the tightness dial and the only one worth touching. `0.05s` is tight,
  `0.1s` breathes, `0.2s` is auto-editor's default. Smaller = tighter.
- `threshold` defaults `4%`. Raise to 6-8% if room tone survives, lower to 2-3% if
  quiet words get eaten.

Writes `CLIP_cut.xml`. Import with File > Import.

### 2. Transcribe

```bash
ffmpeg -y -v error -i CLIP.mov -map 0:a:0 -ac 1 -ar 16000 -c:a pcm_s16le CLIP.wav

whisper-cli -m ~/.cache/whisper/ggml-large-v3-turbo.bin -f CLIP.wav -l en \
  -bs 5 -bo 5 -mc 0 \
  --prompt "Terms used include <the product names, jargon, and numbers spoken in this video>." \
  -ojf -osrt -otxt -of CLIP -np

$SKILL/scripts/whisper_to_premiere_transcript.py CLIP.json CLIP_transcript.json \
  --speaker "Speaker 1" --lang en-gb
```

**`-mc 0` is not optional.** It stops whisper carrying decoded text between windows.
Without it, a quiet passage sends it into a repetition loop that then runs on through
perfectly good audio. Fill the `--prompt` with whatever jargon the video uses — it is
the difference between "n8n" and "NAN".

**Always run the loop check before trusting a transcript:**

```bash
$SKILL/scripts/build_utterances.py CLIP_transcript.json CLIP_utts.json
python3 -c "
import json,sys
u=json.load(open('CLIP_utts.json')); cur=1; bad=0
for i in range(1,len(u)):
    if u[i]['text'].strip().lower()==u[i-1]['text'].strip().lower(): cur+=1
    else:
        if cur>=4: bad+=cur
        cur=1
print('utterances',len(u),'| in identical runs >=4:',bad)"
```

Anything above zero means whisper looped and the transcript is fiction. Check the
level of that region (`ffmpeg -ss S -t 60 -i CLIP.wav -af volumedetect -f null -`);
a mean around -45 dB against a normal -28 dB is dead air the speaker was not
addressing the camera through.

Fix mis-heard domain words **without disturbing timings** (1:1 swaps only). Edit the
`RULES` list at the top of the script for your own vocabulary first:

```bash
$SKILL/scripts/fix_transcript_words.py CLIP_transcript.json --apply
```

### 3. Retake removal → timeline

```bash
$SKILL/scripts/build_utterances.py CLIP_transcript.json CLIP_utts.json
$SKILL/scripts/detect_retakes.sh CLIP_utts.json CLIP_takes.json
$SKILL/scripts/cut_retakes_premiere.sh CLIP.mov CLIP_utts.json CLIP_takes.json [margin]
```

`detect_retakes.sh` asks `claude -p` (the Claude Code CLI, so it runs on your
subscription rather than a metered API key) which utterances are abandoned attempts.
It is instructed to keep the LAST attempt and to leave anything ambiguous alone.
Retries are worth wrapping around it — the CLI intermittently returns a network error
or an expired-token 401 that clears on the next call.

Writes `CLIP_final.xml` (silences **and** retakes) plus `CLIP_cuts.json`.

### 3b. Wordless-blip sweep (mandatory — run after EVERY cut, even silence-only jobs)

Breath, mouth noise and movement inside a long pause sit ABOVE auto-editor's silence
threshold, so the silence pass keeps them as tiny slivers between two cuts. They dodge
verification twice over: a render re-transcription has no words there to read back
wrong, and a quiet-stretch scan doesn't fire because they aren't quiet. **Noise that is
neither speech nor silence falls between both checks** — the first three of these were
found by eye in Premiere before any check caught one.

```bash
$SKILL/scripts/cut_wordless_blips.py CLIP_final.xml CLIP_transcript.json CLIP_utts.json CLIP_takes.json CLIP.wav
```

Flags every kept video fragment whose source span contains no transcript word, and —
with the wav — trims room-tone heads (≥0.25s) and tails (≥0.6s) off kept clips, using a
speech/noise gate **calibrated from the recording itself** (8dB under measured speech
level, floored 6dB above room tone — fixed thresholds are why the blind band existed).
Trims are word-clamped so a quietly-spoken word is never eaten. Appends everything to
the utts/takes files as delete-spans, then **re-run `cut_retakes_premiere.sh` with the
same files** and re-run the sweep — it must print "no wordless blips" before the
timeline ships. Isolation is what makes the cut safe: each blip is a clipitem
bounded by removed silence on both sides, so it cannot be the onset of a kept phrase
(whisper word onsets are too sloppy to prove that on their own). For a silence-only job
(step 1, no retake pass), transcribe anyway (step 2) and run the sweep with empty
`utts`/`takes` files (`[]` and `{"groups": []}`) — the transcript is what defines
"wordless".

### 4. Get the transcript into Premiere

Per clip, by hand: load the clip in the **Source Monitor** (not a sequence instance),
then Text panel > Transcript > `...` > Import > Import Static Transcript.

For a batch, the UXP panel bundled in this skill's `premiere-plugin/` folder does
every clip at once: Window > UXP Plugins > Batch Transcript Import. Install it by
copying the `com.qemoza.transcriptbatch_1.0.0` folder into
`~/Library/Application Support/Adobe/UXP/Plugins/External/`. See "The Premiere
plugin traps" below — it took five rounds to make load reliably.

### 5. Review page (optional)

`CLIP_cuts.json` lands next to the XML. If the user wants to see the cut list as a
page rather than in Premiere:

```bash
$SKILL/scripts/build_cuts_review.py review.html CLIP_cuts.json [...]
```

Only build it when asked. Most people review the cut in Premiere itself.

---

## Rules

- **Never touch the user's sequence.** Output new `.xml` files and say where they are.
  They assemble.
- **Name each sequence after its clip.** auto-editor calls every export "Auto-Editor
  Media Group", so a batch imports as N identically-named sequences. The helpers
  rename to `<CLIP> cut` / `<CLIP> final`.
- **Keep one audio track.** auto-editor emits one per source audio track, so an iPhone
  clip lands with four. The helpers strip to the first.
- **Report both numbers.** "16:18 → 7:45" is the useful sentence, not "done".
- **A parsed XML is not a checked timeline.** Verifying the XML parses is not verifying
  it looks right in Premiere. Say which one you did.

### auto-editor traps

- One `--cut-out` flag **per range**. Passing several to one flag makes it read the
  extras as input filenames (`Input file doesn't exist: 92.75sec,105.26sec`).
- `mapfile` does not exist in macOS bash 3.2. An array built with it comes out empty,
  which looks exactly like "this clip had no retakes". Use a `while read` loop.

### The Premiere plugin traps

- **`host` must be an OBJECT** in `manifest.json` for third-party plugins. Adobe's own
  sample uses an array, which Premiere rejects: *"Expected the host attribute to be an
  object for the 3P Plugin"*.
- **The plugin folder must be named `<manifest id>_<version>`**, inside
  `~/Library/Application Support/Adobe/UXP/Plugins/External/`. No UXP Developer Tool
  needed — Premiere scans that folder. Settings (⌘,) > Plugins > Enable developer
  mode, then restart. The **Settings menu** item called Plugins opens Creative Cloud
  and is the wrong thing.
- **`UXP/PluginsInfo/v1/premierepro.json` is a trap.** Premiere writes it after a
  successful fallback load, containing `{"plugins":[]}` because a hand-installed
  plugin is not registered with Creative Cloud. On the *next* launch it reads that
  empty file **instead of scanning the folder**, and the panel vanishes. Delete it and
  `chmod a-w` its parent directory so it cannot come back.
- **Match clips by their media file path, never by project-item name.** A sequence
  built from `IMG_0059.mov` is called `IMG_0059 cut`, and name matching hands it a
  clip transcript, which silently wipes the sequence's own transcript. `isSequence()`
  inside a try/catch that assumes false on error fails OPEN and does the damage
  anyway. A missing media path fails closed. *(This shipped once and broke a project's
  sequence transcripts — 9 "clips" found where there were 6.)*
- **A sequence caches its transcript separately from its clips**, and importing a clip
  transcript does not rebuild it (known Adobe bug). To tell "import failed" from
  "sequence is stale": open the source clip in the Source Monitor and read the
  Transcript tab there.
- **Diagnose from the log, it names the reason every launch:**
  `grep -i transcriptbatch ~/Library/Logs/Adobe/Adobe\ Premiere\ Pro\ 2026/UXPLogs_*.log | tail`

### Know when to stop

If the transcript panel keeps fighting, the `.srt` files import all at once through
File > Import and carry the same corrected text. Captions on screen, no text-based
editing, no plugin. Offer this rather than burning another round — it has already
cost five.

---

## Learnings

- **Calibrate the speech threshold off SPEECH, not off room tone.** Room tone is
  around -50 dB and speech around -23 dB, so a -38 dB threshold looks generous and is
  not: mumbling, breath and a trailing-off take all sit above it and get counted as
  speech. That merged two takes into one "run" and left **1.9s of near-silence at the
  head of a clip**, which is the first thing anyone spots. Use ~-30 dB (7 dB under
  speech) for the ONSET, and judge the OFFSET by a **sustained quiet run**, never by a
  single dip: fricatives and inter-syllable gaps drop below any threshold you pick, and
  a naive "last sustained level" rule chopped the final word off four clips
  ("...leaving **to humans**", "...developers **to view**", "download your **files**").
- **Then gate on it.** After rendering, scan the render for any quiet stretch >0.35s and
  transcribe **each clip in isolation**. The isolation matters: whisper completes a
  familiar sentence from context, so a whole-render transcript will happily read back
  words that are not in the audio.
- **A restart without a pause is invisible to the utterance splitter.** When the
  speaker restarts a line *without pausing*, `build_utterances.py` cannot find the
  boundary at any `--gap`: whisper's word `duration` is padded to reach the next word,
  so every in-take gap reads as ~0.00s and its `eos` breaks land mid-restart. An
  utterance then straddles the end of a bad take and the start of the good one, and
  cutting it eats real content. What worked: segment by **word index** against the
  written script, then snap each boundary to a real silence gap from
  `ffmpeg -af silencedetect=noise=-32dB:d=0.06`, **clamped between the two words
  either side** so the snap can never cross a word. Feed those spans back in as
  `utts.json` + `takes.json` — the helpers do not care how the utterances were made.
- **The SOURCE transcript hides retakes.** Whisper once read a line as one clean
  utterance over what the waveform showed as three runs (two false starts + the
  keeper). Three real restarts were invisible in the full-clip transcript and surfaced
  only when the RENDER was re-transcribed in isolation. So the render re-transcription
  is a retake DETECTOR, not just a confirmation — read it against the written script
  and chase every doubled phrase. But check physics before cutting: at a splice,
  whisper also invents doubled PHRASES (not just words) — "the goal is to free up the
  goal is to free up" occupied 2.5s of render audio, impossible for 11 words, so it was
  a hallucination, while a doubled phrase that mapped to real separate speech runs
  between silences was a genuine retake. Silence runs (silencedetect -32dB) against
  the claimed words settle it every time.
- **One clip holding two videos works fine** — run `cut_retakes_premiere.sh` twice with
  a takes.json that deletes the other video's whole span, and rename the XML +
  sequence between runs.
- **Verify by re-transcribing the render, not by reading the XML.** Mapping words back
  onto the surviving clipitems looked like it had dropped "thanks for" and "The first
  thing"; it had not — whisper's word starts are up to ~0.9s off. Rendering a
  `--scale 0.25` preview and running whisper over it read back the full script and
  settled it in one pass.
- On the first real batch (6 clips, 50 minutes of 4K) every trap above was found the
  expensive way. Retake detection found ~61 cuts across 5 clips, ~15 minutes removed,
  and the groupings matched what had been done by hand.
- Whisper invented 5,622 words in place of 1,794 on one clip before `-mc 0`.
