---
name: cyber-reel
description: Saed's default editing style for any video he provides (talking-head vertical reels, usually cybersecurity stories for Instagram/TikTok/Shorts). Use whenever he hands over footage to edit, asks for a reel, motion cards, overlays, captions, zooms or SFX on a video. Builds a HyperFrames project from one cards.json - cyber-styled motion cards, word-synced captions, punch-in/push zooms, quiet SFX - and renders a composited MP4, a ProRes 4444 alpha overlay and an SFX stem.
---

# Cyber reel: Saed's house editing style

The first reel made this way, and the reference for how it should look, is `~/Documents/HyperFrame/output/Raw Video 1/` (Oct 2026: UK ICO "password1" story). The template here is the generator from that job. Copy it; don't rewrite it.

## Defaults (don't ask again unless something changes)

- **Who:** Saed, senior security engineer at Google. Handle **@saedctl**. Name is spelled **Saed**: Whisper hears "Said", so fix it in `captionFixes`.
- **Accent:** electric green `#00FF88`. Alert red `#FF3B3B` only for alert, victim and danger stats.
- **Format:** match the source (normally 1080×1920, 30 fps).
- **Safe zones:** no text above y 250 or below y 1500 (bottom 420 px), and stay 160 px clear of the right-hand action rail.
- **Folder layout** (in `~/Documents/HyperFrame`): raw videos go in `videos/`. Each video gets `output/<video file name without extension>/`, holding:
  - `<name>_reel.mp4`: loudness-normalised to about −15 LUFS, −1.5 dBTP.
  - `<name>_overlay-prores4444.mov`: cards and captions on alpha, with the SFX alone as its audio.
  - `<name>_sfx.wav`: the SFX alone.
  - `README.md`: how to edit and re-render.
  - `project/`: the HyperFrames project.

  `render.sh` takes `<name>` from the folder name, so never rename files by hand. Names may contain spaces: quote every path. If several new videos are waiting in `videos/`, ask which one (or all, one at a time).

## Workflow

1. **Tooling.** HyperFrames is the plugin at `~/.claude/plugins/marketplaces/hyperframes`. Run its CLI as `node ~/.claude/plugins/marketplaces/hyperframes/skills/hyperframes/scripts/plugin-cli.mjs <cmd>`, not `npx hyperframes`. In zsh, don't keep that command in a variable and expand it, because it won't word-split: keep only the path in a variable, as in `CLI=…; node $CLI …`. It needs Node 22+ and ffmpeg, both from Homebrew. `claude` is not on PATH.
2. **Probe** the video with ffprobe for duration, resolution, fps and rotation. Take a contact sheet of about 4 frames to find the face and the bright areas.
3. **Scaffold.**
   - Run `mkdir -p "output/<name>"`, then `init project --video "../../videos/<file>" --skip-transcribe --non-interactive --skip-skills --resolution portrait` inside `output/<name>/`.
   - Move the converted mp4 to `project/assets/footage.mp4` and re-encode it with `-g <fps> -keyint_min <fps>`. iPhone exports have keyframes about 8 s apart, which freezes frames when the renderer seeks.
   - Copy in `template/build.mjs`, `template/render.sh`, `template/clean-audio.sh` and the SFX listed in step 7.
   - **Run `project/clean-audio.sh`** to remove static from the voice. Saed's mic hiss becomes audible after loudness normalisation. The script runs highpass 80 Hz → `afftdn` with `nf=-65` (the default floor of −55 misses his hiss entirely) → a gentle `agate`, then puts the result back into `assets/footage.mp4` with the ~25 ms AAC delay compensated. Measure before and after: hiss above 3 kHz in pauses should drop about 16 dB, with speech RMS unchanged. Check sync by comparing `silencedetect` onsets against the original.
4. **Transcribe** with `transcribe "videos/<file>" -d "output/<name>/project" -m medium.en --json`, which writes `project/transcript.json` as word objects with `id`, `text`, `start` and `end`.
5. **Card plan.** Show a table (in → out, type, text of 8 words or fewer, why) and **wait for approval**.
   - **Card types:** `hook`, `terminal` (a password or command typed in, with a red flag), `alert`, `source` (a small tag at the top for the whole cited stretch), `stat` (a `value` that counts up, or a `big` word), `tag` (entity or name), `headline`, `tip` ("WHAT TO DO · n/N"), `quote` (verbatim only, with attribution), `end` (comment-keyword CTA plus handle), `profile` (the self-intro: LinkedIn-style card with a round photo, an accent ring that draws on, a verified shield, the role, a follower count-up and location; used at "I'm Saed…" instead of a plain name `tag`).
   - **Profile card data:** `{"type":"profile","label":"ABOUT ME // LINKEDIN","name":"Saed","role":"Senior Security Engineer|at *Google*","followers":91140,"connections":"500+","meta":"London, UK · Kubestronaut 🏆","photo":"assets/avatar.png","top":270}`. Copy `template/avatar.png` (cut from his LinkedIn screenshot, 428 px, transparent circle) into `project/assets/`. Follower count as of Oct 2026: ask him if it may be out of date. Leave out his pronouns line from LinkedIn.
   - **`top` (px, at least 250):** lifts a card above a high-sitting face. Use it only when no source tag is on screen.
   - **Timing:** only one main card at a time. Hold each for at least 1.5 s and 0.3 s per word.
   - **Placement:** main cards and tags sit in the top band (y 340 and down), so they never overlap a main card in time. Captions own the bottom band.
   - **Don't invent facts.** Mark approximations ("~3,300"). If a story has no outside quote, quote Saed's own line.
6. **Write `project/cards.json`.** Start from `template/cards.example.json` and fill in `settings`, `cards`, `captionFixes`, `camera` and `sfx`. Set `settings.focus` to the face centre in px (for example `"540px 1150px"`) and `settings.duration` to the ffprobe length.
7. **SFX.** Use only the bundled Pixabay library at `~/.claude/plugins/marketplaces/hyperframes/skills/media-use/audio/assets/sfx/`, which needs no attribution, and copy `CREDITS.md` too.
   - **Which sound for what:** glitch-1 or glitch-2 on the hook, alert and danger stats; typing on the terminal; impact-bass-1 on the red flag; pop or ping (rotated) on counters landing; click or click-soft on tags and tips; whoosh or whoosh-short on headline, quote and end cards; pop on the Follow button.
   - **Volume:** keep effects quiet, because Saed said they clashed with his voice at first. Use per-cue volumes of about 0.07–0.11, glitches about 0.04–0.06.
  - **Match the voice level:** measure the voice first with `audio "videos/<file>" --json`. Recording levels vary (Video 1 was −24 LUFS, Video 2 was −29). Set `settings.sfxGain` so the rendered `<name>_sfx.wav` lands about 6–7 dB under the voice: 1.0 for a −24 voice, 0.55 for −29. Re-measure after rendering.
   - **Leave out** riser and error, and don't put sounds on every label as it types.
   - **New sounds:** add each one's length and onset (from `audio <file> --json`) to `SFX_INFO` in build.mjs.
8. **Camera.** Use `punch` (0.25 s) on the reveal of each key number or name, `push` (a slow creep over a card's length) on narrative or quote cards, and `out` (0.35 s) on topic changes and before tips.
   - Scale range is 1.06–1.18. Open the hook tight (`from: 1.15`) and pull back to 1.0.
   - End with a slow push under the end card.
8b. **B-roll with a Loom-style face bubble** (optional; Saed asked for it on long videos from Raw Video 4 on, Oct 2026). Use it to change the picture every 15–25 s.
   - **Segments:** each `broll` segment shrinks the footage into a 360 px circle at the bottom left (x 64, y 990). An iris closes on the face first, then the circle shrinks into place. Set `settings.bubbleFocus` (the footage px that lands in the circle's centre, for example `[600, 1150]`). The layout above the bubble is replaced by the segment's content.
   - **Types:**
     - `shot`: a screenshot from `videos/<name> assets/` (copied by render.sh). `hl` is a highlight box as `[x%, y%, w%, h%]`, with `tag` and `hlAt`. A missing image shows a grey placeholder.
     - `flow`: steps that appear at their `at` times.
     - `compare`: left vs right.
     - `bigquote`.
   - **Chips:** `chips` (short stats with `at` times) pop in to the right of the bubble.
   - **Back-to-back segments:** segments with a gap under 0.2 s stay in the bubble.
   - **No zooms inside a segment:** put an `out` camera move just before each segment starts.
   - **Real sources only:** screenshots of real outlets come from Saed. Never recreate a Reuters, FBI or company page; use the placeholder until he supplies one. Diagrams (`flow` and `compare`) are fine to make.
   - **Overlay MOV:** the B-roll layer appears as full-frame graphics, but the bubble needs the footage, so it isn't in the overlay.
8c. **"Hold for 2×" button** (`settings.speed`). A pill pops in at `in` (10 s), then collapses into a round 2× button at the right (right 136 px, top 1200 px: clear of his face in the full-face shots and of the platform's like/comment rail). It stays until `endBefore` (15 s) before the end. Instagram and TikTok have native press-and-hold 2×; the button only tells viewers about it, because a rendered video can't contain a real button.
8e. **Short versions** (`settings.cuts.<label>.keep`, for example a `60s` cut). Saed asked for a separate 1-minute version of Raw Video 4. Pick the hook, the one or two strongest explainer beats, the tips and the CTA, and cut on sentence ends (word `end` times in transcript.json). Back-to-back stretches separated by less than 0.1 s can be merged. `cut.mjs` (run by render.sh, or alone as `node cut.mjs 60s`) cuts them from the finished reel with 15 ms audio fades, so no re-render is needed.
8f. **Blur passers-by** (Saed asked from Raw Video 5 on, Oct 2026). Always check for bystanders.
   - **Find them:** look at a 2 fps contact sheet, then run a motion check on the background strips either side of the face (`fps=10,crop,tblend=difference,signalstats` YAVG spikes). Spikes on both sides at once are camera jolts; spikes on one side need a look.
   - **Track the face:** step through 10 fps crops with `drawgrid` to read source-pixel boxes every 0.1 s. Write them to `privacy.blur` in cards.json (`from`, `to`, `x`, `y`, `w`, `h`), padded about 35 px, with windows that overlap slightly.
   - **Bake it in:** run `node blur-faces.mjs`. It writes oval gblur patches into `assets/footage.mp4` from `assets/footage-src.mp4`, so it's safe to re-run. HyperFrames' own Blur and Pixelate are whole-media only and can't isolate one face.
   - **Check it:** look at the result frame by frame.
8g. **Layout knobs** for awkward framing:
   - `settings.captionBottom`: the default 420 puts captions under the beard. When the face sits low (beard below y 1500), use 980 to put captions above the head, at y 850–940.
   - `settings.speed.top` and `settings.speed.right`: the 2× button position. Saed asked for it higher and further right twice; the latest is top 740, right 36, which sits right of the cards (x 932–1044). Above y 1000 the like/comment rail isn't in the way.
   - `settings.shotMaxHeight`: caps screenshot height. Use 430 when captions sit above the head, so screenshots don't run into them.
   - Card `size` and `top`.
8h. **Mixed style: cyber + illustrated scenes** (Saed's preferred look for engagement from Raw Video 5 on, Oct 2026). Alternate the two looks every few seconds.
   - **Cyber:** dark panels, glitch type and real source screenshots, for news, proof, tips and the CTA.
   - **Illustrated scenes:** bright, flat KodeKloud-inspired scenes for explanations. They have an indigo-to-purple gradient, white rounded cards, flat SVG icons, Poppins type and back.out pop-ins. Never use KodeKloud's name or branding on screen.
   - **How to use them:** add broll segments with `"type": "scene", "scene": "<name>"`, using the library in `template/scenes.mjs` (`whatis`, `ssh`, `keys`, `concern`). Each scene takes optional cue times (for example `copyAt`, `legitAt`, `loadAt`, `c1At`) to land on the spoken word.
   - **New scenes:** add new explainers to scenes.mjs in the same shape, `({ id, D, loc, b }) => ({ html, js })`. Keep content between y 264 and about 830, x 64–900.
   - **Transitions:** a scene that follows another segment opens with an iris from the face bubble.
   - **Captions:** keep the cyber captions throughout. Switching caption styles mid-video looks jarring.
   - **Reference:** `output/Raw Video 5 - Mixed style/`. The all-cyber version is `output/Raw Video 5/`, and the illustrated-only style test is `output/Raw Video 5 - KodeKloud style/`.
8d. **Instagram cut** (`settings.igCut`). Instagram Reels cap at 3 minutes. `remove: [[from, to]]` drops flubbed stretches, and `speed` (for example 1.12) speeds up with the pitch kept. render.sh writes `<name>_reel-instagram.mp4`. The TikTok/full version stays untouched.
9. **Captions** are automatic from the transcript.
   - **Grouping:** at most 4 words and 22 characters, breaking at punctuation or a pause of 0.3 s or more.
   - **Look:** a white 64 px Inter 900 pill at y ~1410–1500 (below the beard: Saed asked for it lower, Oct 2026), with the spoken word in accent colour.
   - **Fixing words:** fix misheard words by id or text in `captionFixes`, and put the CTA keyword in caps and quotes. Map a word to `""` to delete it, which merges split names: "Trader" → "TraderTraitor" and "Traitor" → "".
   - **Decimal counters:** `stat` cards take `decimals` (for example `$6.3` billion with `"decimals": 1`).
10. **Build and check.**
    - Run `node build.mjs`, then `lint` and `check --json`. You can ignore `line_unread` warnings on labels (each label is split into per-character spans for typing) and `composition_file_too_large` on captions.html.
    - Run `snapshot --at …` across every card type, zoom and caption, and **look at the contact sheets**. Watch for the face under a card, text in the safe zones, and wrapping.
11. **Render** with `./render.sh`, which takes about 4 minutes for 90 s.
    - Verify both durations equal the source, the MOV is `yuva444p12le`, and run `audio reel-preview.mp4 --json` to confirm about −15 LUFS, a true peak of −1.5 or lower, and no clipping.
    - Write `output/<name>/README.md` with how to edit and re-render.
    - Say in the reply that the levels were measured, not heard.

## Design system (in build.mjs; keep it consistent)

- **Panels:** dark, translucent `rgba(8,11,13,.82)` with a 22 px blur, a 20 px radius, 36×44 px padding and a 2 px accent border at 38%.
- **Type:** JetBrains Mono 30 px for labels and data, letter-spaced. Inter 900 for headlines: 84 px, the hook 104 px, counters 210 px. Nothing under 28 px.
- **Motion:**
  - Panel: scanline clip-path wipe in with a sweep bar, 0.35 s `power3.out`.
  - Label: terminal-style typing with a blinking caret.
  - Headline: RGB-split glitch in.
  - Exit: 0.25 s `power2.in`.
  - Every tween is `fromTo`, and exits use `immediateRender:false`.

## HyperFrames gotchas learned the hard way

- **One root per project.** The transparent overlay is the same `index.html` rendered with `--variables '{"footage":0}'`, which sets the footage host's opacity to 0.
- **Zooms.** The video must be the timed element. Footage and zooms live in `compositions/footage.html`: untimed `#cam` wrapper → timed `<video class="clip">`, with the camera timeline in that scene.
- **Big stat words** (`big`) auto-shrink to fit the panel (`bigWordSize` in build.mjs), so a long word like BACKDOORS is fine.
- **`contrast_aa_failure` on translucent panels** over bright curtains can be false positives, because check samples the footage behind the panel. Confirm in a snapshot.
- **Captions** live in one sub-composition host with `data-track-kind="captions"`.
- **Loudness.** A loudnorm pass after the render gives about −15 LUFS. Gain on the footage alone would clip, since the source peaks around −4 dBTP.
