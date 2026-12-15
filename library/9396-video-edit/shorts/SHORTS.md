# Shorts from a long video

Turn one long video (usually the creator's own YouTube upload) into a batch of vertical reels for Instagram Reels, TikTok and YouTube Shorts. Each reel tells one idea, opens with a picture and a sentence that make a stranger stop, keeps the creator's own words, and ends on a CTA that grows naturally out of that idea.

Read this whole file, then `taste.md` (what this creator approved and rejected, in her own words), then the creator profile (`~/.claude/video-edit/profile.md`). `taste.md` and the profile override any default below.

## What "done" looks like

- One vertical MP4 per idea: 1080×1920, 30 fps, H.264 High, BT.709, AAC 320k, −14 LUFS, true peak ≤ −1 dBTP. Usually 40–70 s.
- A short edit report: for every reel, the source timecodes it joins, why that hook, the CTA, and which reel to post first.
- A posting plan with a ready caption per reel (short, lower-case first letters, the full-video link, a few hashtags).
- Everything learned about the creator's taste written back into `taste.md` / the profile, so the next video starts from there.

## The rules that never change

These come from rejected versions. A new layout or a new video does not reset them.

1. **Story first.** A reel is 3–6 long pieces (typically 6–20 s each), each a complete thought that makes sense to someone who never saw the long video. Keep the speaker's own connecting sentences. Never splice half sentences from different minutes, never start a piece with a word that points back to something not shown ("bizde ise", "daha demin", "bunu"). Write the reel's full spoken script down and read it as a viewer before building anything.
2. **One idea per reel, as many reels as the video has ideas.** Find every idea that stands on its own (usually 3–6 in a 15-minute video). If two ideas end at the same place, keep the stronger one.
3. **The face is never close and never zoomed.** From a full camera frame, show a medium-shot face card that follows the face (see "The reel formula"); never a tight crop, never stuck to one side. A circle-cam recording with no raw camera is shown as the whole circle at a medium size (it already is a medium shot). Never crop inside it, never animate it bigger, never freeze it. A size change happens only while it is hidden.
4. **The subject is never cropped or zoomed either.** A website or app is shown whole: the 16:9 screen, full width. Do not cut it left/right into a vertical slice, do not punch in.
5. **Every visual matches the sentence it sits under.** If the source shows something else at that moment (a GitHub page while she talks about the site), show the right material (b-roll from another minute) or a designed card. Never put a different face or a face over the subject.
6. **Cut on silence, verify by ear-substitute.** Cuts sit in measured quiet (10 ms energy), and `joins.py` re-transcribes every join. A leftover syllable or a clipped word is a defect.
7. **End on the last word.** The end card arrives the moment the last word's energy ends. No dead stare, no sentence cut off.
8. **Watch the whole reel before delivering**: stills at the beats, a 2 fps contact sheet of the whole render, 10 fps around the hook and each transition, loudness. Say what was not checked.

## The reel formula (default for every topic, since 2026-11-26)

Approved on nine reels cut from two long videos ("çok iyi olmuş, bayıldım … viral reels lazım"). Use it whatever the topic is; the web-project layout in section 7 is the one variant for reels that show a website.

### Skeleton

```
0 s        HOOK: a giant title on the top of the frame + the face card + the strongest sentence of the video
           (readable on frame 0; slam + a small camera kick)
~6–10 s    the face leaves; the idea is told full-screen with animations while the voice goes on,
           one explanatory animation under every sentence
middle     the face returns once, for a turning-point sentence
end        face + a summary title → the channel end card the instant the last word ends
```

60–90 s is fine when every sentence carries information.

### The double hook

1. **Text and voice both hook.** A giant title is on screen from frame 0, and the audio opens on the video's strongest line. Pieces are reordered for it: the strongest line is usually a question from the middle of the long video ("Bu şirketler neden şimdi hep birlikte çalışan kodlarını değiştiriyor ve sen de aynısını yapmalı mısın?" from 0:32; "Yapay zekâyla yazdığınız projeler hatasız olabilir mi? Hayır. Olamaz." from 2:26).
2. **A question everyone shares beats a news opener.** "Cloudflare went down on 18 November" speaks to people who follow the news; "can the code you write with AI be bug-free?" speaks to everyone. Do not drop the news: it comes right after the question as the proof.
3. **Use the speaker's own bridge line into the proof** ("Bakın şimdi sizlere şöyle bir örnek vereceğim"). When the long video already runs question → proof, take it as one continuous piece: fewer cuts, a natural flow.
4. **The first sentence must stand alone.** Cut openers that point back ("Peki", "Yani", "bu"): "Peki bu şirketler…" → "Bu şirketler…". When the word cannot be cut (no pause after it), the first frame explains it: when she says "bu şirketler", the six company logos already sit on the face card's lower edge.
5. **The title follows the voice.** When the sentence turns ("…ve sen de aynısını yapmalı mısın?"), the title swaps with a glitch and a kick. Spoken key words pulse; a one-word answer lands as a stamp ("Hayır." → a red **HAYIR.**).
6. **Across a batch, no two reels open the same way.** Compare the opening sentences and the big scenes of all reels before delivering; parallel builds do not see each other.

### The face card

- Medium shot from the full camera frame: a 960×900 rounded card with a thin accent border at y 560–1460, the full frame height of the source (e.g. `crop [380, 0, 1800, 1440]`, `scale 0.625` from 2560×1440), so the face is about 35 % of the card width (a 1000 px crop made it 54 %: "çok yakın").
- **It follows the face.** `tools/facecard.py` samples the source at 6 fps, finds the face with Apple Vision (`tools/faces.swift`), smooths it (Gaussian, σ 0.7 s) and writes `track.json`; `kit.faceCard` pans the frame inside the card every frame (a fixed crop left her "stuck to the right").
- **Only in a few windows:** the hook, one middle beat, the closing. No small circle in between ("küçük duruyorum").
- **When the long video only has a camera bubble** (a screen recording), look for the raw camera files first and find each piece in them with `tools/camalign.py` (audio-envelope cross-correlation; one 2.5-minute raw take matched frame-exact). Without a raw camera, show the bubble whole at 550–640 px.
- Badges (logos, "Rust 🐞", "Fable 5.2 · lider") ride the card's **lower edge** over the chest and microphone. Nothing ever covers the face. Captions in a pill at y 1500, below the card.

### One explanatory animation per sentence

Lock every beat to its word with `at('word')`, pick the form that explains the sentence, and do not reuse the last form. The vocabulary that worked:

| Form | When | Example |
|---|---|---|
| Logo strip + progress (1/6 … 6/6) | a list told item by item | six companies that rewrote working code |
| Migration chip (old struck out → new slams in) | "moved from X to Y" | ~~TypeScript~~ → Go, Zig → Rust |
| Race bar + counter | speed or ratio | TS 1× vs Go 10× → "10 kat daha hızlı" |
| Code scramble | a rewrite in another language | `compile.ts` glitches letter by letter into `compile.rs` |
| Terminal: typed command, warning → success | install, command, error | `npm install` → "⚠ Node.js gerekli" → "✓ Node gerekmez" |
| Real chart wiped in left to right + highlight box | data | Google's Android Rust/C++ chart, 2025 framed |
| Big counter (riser → boom + kick) | one striking number | 0 → 535.000 lines, %31, 3.000.000 jobs |
| Calendar / clock flip | duration, time | day 1 → 11; outage 11:20 → 17:06 |
| Stamp | a verdict | HAYIR., ÇÖKTÜ., ÜCRETSİZ |
| Concept demo | explaining a term to someone who never heard it | a form where "yirmi" typed into an age field turns red; two lanes: a typed language stops the bug at compile, JavaScript lets it explode at the user |
| Logos flying into boxes (absorbed, counters climb) | grouping, the conclusion | six logos into Go (1) and Rust (5) |
| Loop diagram with a travelling dot | a feedback process | agent ⇄ compiler, try 1 ✕ → try 2 ✓ |
| Drawn story beat | an anecdote | a 21-storey building, the lift panel says ARIZA |
| Real evidence screenshot | the source of a claim | the CEO's apology post, a paper's figure |
| Decision tree | a guide worth saving | goal → language, "🔖 Kaydet, lazım olur" |

- **Informative, for everyone** ("herkese hitap etmeli"): explain the term before using it. A correct extra fact the speaker did not say is fine when real evidence backs it (Microsoft's own "10× faster" announcement); anything illustrative is labelled "temsili" on screen. Never invent a number.
- Motion: push between scenes, whip between items of a list (both with motion blur), cards settle with `back.out`, a camera kick (`kit.shake`) only on slams, booms and stamps. Background: the drifting dot grid.
- Titles that can grow go through `kit.fit` (the longest line is measured and shrunk to the width).

### Sound

Mixkit only (free licence, no attribution; downloaded per user by `sfx_fetch.py`). slam on frame 0 · impact/glitch on a title change · swoosh on pushes · whip inside a list · pop/softpop on items · riser → boom on the big number · glitch/click on an error · confirm/win on success · type while typing · sparkle on logos. Ducked under the voice, final −14 LUFS, true peak −1 dBTP.

### The channel end card

"Devamı YouTube kanalımda." over a channel card built from the creator profile: avatar, name, @handle, the subscriber count counting up from 0, the video count, the channel tagline, and a white "Subscribe" button that gets pressed ("Abone ol" → "🔔 Abone olundu", click sound); topic chips and "Link açıklamada ↓" under it (`kit.channelCard`). The numbers live in the profile (`channel_card`); update them there as the channel grows.

## Workflow

### 0. Set up

- Make a project folder **outside iCloud/Dropbox** (e.g. `~/Developer/<video>-shorts`): synced files get evicted mid-render and downloads stall. Check free disk space first (`df -h`). Ask before deleting anything to make room; propose specific regenerable files (old proxies, render parts).
- Copy the engine: `cp -R $SKILL/shorts/engine PROJECT/shared`, then `python3 $SKILL/shorts/tools/sfx_fetch.py PROJECT/shared/sfx` (Mixkit free sound effects; downloaded per user, never committed).
- `PROJECT/shorts.json`: `{"wav": "src/long.wav", "words": "work/words.json", "clips": "media/clips/clips.json", "fps": 30, "lufs": -14}`.
- yt-dlp needs Python 3.10+ (`python3 -m venv venv && venv/bin/pip install -U "yt-dlp[default]"`, then `YTDLP=venv/bin/yt-dlp`).

### 1. Get the long video without filling the disk

```bash
python3 $SKILL/shorts/tools/fetch.py info  URL      # title, views, upload date, chapters, description (links!)
python3 $SKILL/shorts/tools/fetch.py audio URL      # src/long.wav, the clock for everything
python3 $SKILL/shorts/tools/fetch.py proxy URL      # 480p watching copy
```

Do **not** download the whole 4K file. Later `fetch.py clips URL A-B …` stream-copies only the ranges the reels use, in the best quality (4K VP9), keeping the source timestamps (`-copyts`) so each clip's real start is read back, not guessed. Run `clipcheck.py` after every fetch: a clip that is off by a keyframe interval breaks lip sync.

If the creator has the project files (the website itself), prefer a live capture (`sitecap.mjs`) for the subject: no camera bubble, any moment, any timing.

### 2. Watch it

```bash
python3 $SKILL/shorts/tools/sheet.py work/yt/proxy.webm work/sheets/all.jpg --fps 0.2 --cols 6 --w 256   # the whole video, one frame / 5 s
```

Look at every sheet. Note: chapters, where the creator's camera is (full frame, a circle in which corner, absent), which stretches are clean full-screen footage (no camera bubble: intros, title cards, b-roll), the most striking motion. For the creator's reference reels, look at the **first 3 seconds at 4 fps**: how picture, sentence and text arrive together.

### 3. Transcribe and read

```bash
python3 $SKILL/scripts/transcribe.py --project . src/long.wav --lang tr
```

Flatten the utterances into `work/words.json` (`{"words": [{w, s, e}]}`). Read the whole transcript. Whisper mishears names: fix captions per reel with `fix` / `fixSeq` (Claude, Scrollcraft, Awwwards, yazılımcı…). If a model path is in iCloud (`~/Documents`), it may be a placeholder: use a local cache.

### 4. Map the camera and the clean footage

```bash
python3 $SKILL/shorts/tools/bubtrack.py fit media/clips/<clip> --off <clip start> --at 412.0 --guess 3344,1688,436
```

When the source shows the full camera frame (a talking head), track the face instead and use the face card:

```bash
python3 $SKILL/shorts/tools/facecard.py media/clips/<clip> REEL/track.json --from 120 --to 215   # source seconds
python3 $SKILL/shorts/tools/camalign.py REEL --final src/long.wav --raw ~/Desktop/<raw>/*.mov     # bubble-only source: find each piece in the raw camera
```

Measure the camera bubble (centre, radius in source pixels) in every stretch you use; it moves between chapters and can bounce in at the start of the video. The face layer crops just inside the bubble (`cropBySeg` per segment). Where the bubble slides in, `bubtrack.py track` follows it frame by frame and writes `mask.json`; the face circle then opens like an iris instead of showing a black wedge or zooming.


### When the long video is the creator's own Claude edit project

Use the project folder, not the YouTube copy: the finished render (graphics included) for the panel, the clean program
(screen + camera, no graphics) for the face, and the uncompressed program audio. Words with program times are usually
already there (program.json). Two things move in such a video and must be followed, not guessed:

- **The recorded camera bubble** changes corner between recordings: pass `cropRuns` (source time ranges → crop) to the
  face layer in `spec.json` instead of one crop.
- **The finished edit's own face circle** glides to a slot on boards and back. `facetrack.py` finds it on every sampled
  frame by comparing the edit with the clean program (same face, same frame) along the line bubble → slot, and writes
  `media/facetrack.json`; the scene covers it with a halo wherever it is. Where the edit shows two faces (a result video
  playing beside the speaker), cover both or dim the panel behind a number card: never three faces.

`prep.py` also writes `env.json` (voice level, 60 per second) for scenes that visualise the voice, `dedupe` removes
Whisper's doubled words, `insert` adds words Whisper missed, and `drop [seg, word, n]` removes one exact occurrence.
Generated demo sounds from the long video (noise, whoosh, chime) are usually recorded quietly: normalise them to −1 dBFS
before mixing or they vanish under the voice.

### 5. Find the ideas and write the scripts

For each candidate idea answer, in writing:

- **Why would a stranger stop in the first second?** (a striking picture + a sentence that opens a question)
- **What do they get if they stay?** (the answer, a method, a list, a reveal)
- **What makes them act at the end?** (follow for the next part, save a list, comment an answer, ask)

Then build each reel's script from the creator's own sentences: 3–6 pieces, read aloud in order, **the hook sentence first** (see "The double hook"): hook → proof or story → explanation → conclusion. A hook can be a sentence from the middle of the video joined with a picture from minutes later; the meaning must stay hers. Good endings repeat or answer the opening (R1 opened on "kesintisiz deneyim" and ended on "kesintisiz bir akış").

CTA patterns that fit an idea instead of being pasted on: a hook reel → "follow, the next part is the 4 skills"; a list → "save this list, links in the description"; an opinion or a set of choices → "which one? comment the number"; the creator's own spoken invitation ("yorumlara yazın") → use her words and put the card right after them.

### 6. Cut

`REEL/spec.json` (see `prep.py`): segments in source seconds, layers (`full` panel, `face` circle) with crops and b-roll `ranges`. Find each cut point in measured silence (`exact: true` with the quietest 10 ms window), not at Whisper's word times, which can be 0.1–0.3 s off.

```bash
python3 $SKILL/shorts/tools/prep.py REEL --no-frames        # audio + timeline; read the printed script
python3 $SKILL/shorts/tools/joins.py REEL --model <whisper>  # what Whisper hears across every cut
```

Check every join in the reel audio at 20 ms resolution: the inserted pause must be a steady room level with no burst
at its start (2026-11-25: a breath inside the "quietest" room-tone window played at every cut, she heard it as
"ımlama" everywhere), and no voiced energy may run across a cut (two words with no pause between them: move the cut to
a real pause found by energy, or fade 50–60 ms at the minimum). Whisper word times are 0.1–0.3 s off; never cut on them.
When the face is off screen there is nothing to "breathe" for: no inserted pauses. `tools/tighten.py REEL --write`
puts every cut right after the last sound and right before the first (0.1–0.15 s between sentences, "neden
bekletiyorsun"); fix 'joined' edges by hand at the energy minimum.
Repeat until every join reads cleanly (no "ama burada", no "vermediğimde"). When two words run together with no pause, start the piece at the next sentence instead.

Give every join air and a real pause: `"air": [0.1, 0.3]` keeps the recording's own quiet around each piece and
`"pause": 0.5` inserts room tone from the recording where two pieces would otherwise run together (a segment's own
`"pause"` sets a longer beat before it, e.g. 0.75 s after a chapter's last line). The held frames sit under the join's
full-screen sweep. `"air": [0.1, 0.3]` in spec.json keeps up to 0.1 s of the recording's own quiet before and 0.3 s
after each piece. Without it the next sentence starts before the last one has landed and viewers hear it as a cut-off.
For a doubtful ending, transcribe the piece alone with three candidate end points (e.g. b, b+0.1, b+0.2) and keep the
first one where the last word is complete. Never trust one energy dip: a word can break in the middle ("repo|ya" had a
50 ms silence before "ya"; the cut there sounded like "repo…" and she heard it as "inanılmaz hızlı kesiliyor").
Captions show what is heard: if a filler stays in the audio, start the piece after it rather than only dropping it
from the captions.

### A line the recording does not have (voice clone)

`tools/tts.py` speaks a line in the creator's own Fish Audio voice (`tts.py pick` ranks her models against the real
recording; `tts.py say` writes the wav). Use it for a bridge line or a whole extra reel, never to put words in her
mouth she did not approve, and always say it on screen. A spec can bring its own voice track (`"wav"`, `"words"`), and
its panel can show any moment of the long video through views (`[t, sourceSecond]`) and `ranges`.

### 7. Build the scene

Each reel is `REEL/index.html` + `scene.js` (+ `style.css`), using `shared/engine.js` (time, words, layers, captions, effects), `kit.js` (push/whip/pop with motion blur, swap, typer, counter, end card) and, for web projects, `webpanel.js`. Start from `examples/web-reel/`.

Web-project reel layout (1080×1920, Instagram-safe):

| Zone | y (px) | What |
|---|---|---|
| platform UI | 0–250 | Reels/TikTok/Shorts header: nothing here |
| panel | 300–908 | the screen recording, 1080×608, uncropped; one big card at a time on top of it when the screen is too small to read |
| face | 944–1464 | camera circle, 520 px, whole, fixed from the first frame; name + "Developer · YouTuber" on its lower edge for the first sentence |
| caption | 1500–1560 | 1–3 words, 36 px below the face (never touching it) |
| platform UI | 1590–1920 and the right edge | username, caption, buttons: nothing important |

For a website reel, keep it calm: no header line, no step boxes, no meters or decorative animations. Panel + face +
caption, and the one card that explains the sentence being said. (A topic reel follows "The reel formula" instead:
the animations are not decoration, each one explains its sentence.) When the long video has its camera circle on one side, **crop the panel to
the other side** (16:9, e.g. `[160, 230, 2320, 1305]` of a 4K frame with the bubble on the right; `cropBySeg` /
`cropRuns` when it moves): the screen gets closer and no second face, disc or blur is needed. Check every crop on a
real frame (`facetrack.py` misses bubbles, look). When the long video already shows a card that says it (an agents
list, a claim chain), do not add a second copy.

- When the source has no camera (full-screen graphics), the face circle slides away and the panel settles to the middle (y 500); use the space under it for one explanation card. It comes back when the camera does.
- The source's own camera bubble stays out of the panel by cropping (above); the halo is only for sources where no crop avoids it.
- **Face for the hook, voice for the rest** (2026-11-25, round 6): after the hook the face circle fades out inside a
  pause and the reel becomes a face-free canvas (real pages, cropped from the clean program without overlays, plus
  animations synced to her words); cuts are then invisible and need nothing. Bring the face back only for a closing
  line without cuts. A cut while the face is visible gets a 0.2 s dip of the circle. Do NOT put a full-screen sweep on
  every cut (rejected as "saniye başı geçiş"). Pattern: cedit-shorts `shared/cv.js` (`cvKit.faceOut`, `takes`).
- **Never blur her face**, not even for a few frames ("iğrenç duruyor"). Every cut (joins between pieces and the long
  video's own cuts inside a piece) hides under a full-screen sweep: `engine/sweeps.js` (`Z.sweeps(K, {cuts, labels})`).
  Chapter joins carry a big title on the slab (`labels['seg:<id>']`, `labels['src:<second>']`); a reel in a generated
  voice uses `extra: [[t, key]]` to open each step with one. Captions stay above the slab, so a sentence never vanishes.
  Do not label a sweep with the number the next card is about to reveal.
- Views (`G.views([[t, {top, src, hold, face, halo}]…])`) choose what the panel shows when: the source moment itself or b-roll (`src`) from another minute where the picture matches the words. `hold` freezes only a title card, never a face.
- Borrow the subject's design language (its serif, its accent, its motifs) so the reel is not a template. Use sound effects from the Mixkit library under the voice: slam on the first frame, swoosh on panel moves, whip on card swaps, pop/click on items, a sparkle when the site's best moment lands, whoosh + sparkle on the end card.

### 8. Check, render, deliver

```bash
python3 $SKILL/scripts/serve.py --project . --port 5611 &
node --experimental-websocket $SKILL/shorts/tools/render.mjs REEL --project . --port 5611 --stills work/st/REEL --at 0.3,4.6,13,26.5
PYTHON=python3 node --experimental-websocket $SKILL/shorts/tools/render.mjs REEL out/REEL.mp4 --project . --port 5611 --workers 5
python3 $SKILL/shorts/tools/sheet.py out/REEL.mp4 work/sheets/REEL.jpg --fps 2 --cols 9 --w 200
python3 $SKILL/scripts/loudness.py out/REEL.mp4
```

```bash
python3 $SKILL/shorts/tools/jumpcheck.py out/REEL.mp4          # face cuts left visible (must be 0 apart from the end card)
```

Look for: a static stretch (the source paused on one scene: swap the b-roll), black panels (frames outside the fetched ranges), a face visible in the panel without its halo (the bubble bounced in), titles wider than the frame, captions over the face, the end card arriving late. Then compare the reels of the batch with each other (opening sentences, big scenes), copy the finals with readable names into one folder in posting order (`1. Gün - <series> 01 - <title>.mp4`), write the posting plan and the report.

## Pitfalls already paid for

| Symptom | Cause | Fix |
|---|---|---|
| Lip sync off by 0.4–6 s on some clips | stream copy starts at an earlier keyframe / HLS segment and resets timestamps | `fetch.py` keeps `-copyts` and reads the real start; `clipcheck.py` after every fetch |
| Empty file with `-copyts` | `-t` as an output option is compared with absolute timestamps | `-t` before `-i` |
| Reel 3 dB too loud (−11 LUFS) | mono voice duplicated to two channels | `mix.py` upmixes mono at −3 dB |
| Last word cut / leftover syllable | cut placed at Whisper's word time | cut on measured silence, check with `joins.py` |
| A word animates at the wrong moment | `at('Ve')` matches an earlier "ve" (case-insensitive) | use a source time `R(seg, t)` or a rarer word |
| Black wedge in the face circle at the start | the bubble was still sliding into the recording | `bubtrack.py track` + iris mask |
| End card covered by the panel | the panel has its own stacking context | `.outro` z-index above everything |
| Turkish uppercase turns "Gilded" into "GİLDED" | `lang="tr"` + `text-transform: uppercase` | wrap English words in `lang="en"` (engine does known names) |
| iCloud file never downloads (`dataless`, read times out) | the file is a placeholder | ask the creator to "Download Now" in Finder, or use the video itself |
| "Too close", "stuck to the right" | a fixed 1000 px crop of a 2560 px camera frame | full frame height + `facecard.py` tracking (`kit.faceCard`) |
| The face card goes black for 2 s after a re-cut | segments changed; old frames existed at the checked points so the gap was skipped | `prep.py` now checks every frame of a range; or delete `media/<layer>` before re-prep |
| The hook's logos stacked over the face | badges kept `position: relative` from a shared class | badges are absolute, on the card's lower edge |
| Viewers ask "which companies?" | the opening sentence points back ("bu şirketler") | cut the pointer word, or let frame 0 show what it refers to |
| The end card broke in one reel | the reel's own `.st` class matched the card's | end-card classes are prefixed (`ch-`) |
| Two reels of a batch open on the same sentence | built in parallel, never compared | compare openers and big scenes before delivery |
