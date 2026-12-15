# Reading a reference and brand guidelines (kickoff steps 2 and 3)

## A. The reference video (`scripts/analyse_reference.py`)

Without a reference, the skill invents a style; with one, it starts from what the user likes. The analysis is done with the skill's own code: no other skill is needed.

### 1. Load and analyze

1. Link (YouTube, TikTok, Vimeo, X...) or local file (`.mp4`, `.mov`...). If the link will not download (TikTok sometimes blocks it, private video), ask the user for the file.
2. Run: `python -I scripts/analyse_reference.py "<link or file>" "<project>/reference"`
   - `--debut` and `--fin` (start and end, in seconds) to keep only the useful part (for example the ad in the middle of a creator's video);
   - `--seuil 0.2` (cut detection threshold) if soft cuts are missed, `0.4` if plain movement is mistaken for cuts;
   - `--largeur 1024` (frame width) if on-screen text must be read.
   Requirements: ffmpeg; for a link, yt-dlp (`pip install yt-dlp`). Whisper transcription (OpenAI, paid, sends the video's audio online) is off by default: add `--whisper` to run it (`OPENAI_API_KEY` in the environment or in `~/.config/motion-barel/.env`); without `--whisper`, listen to `son.wav` to tell whether there is a voice.
3. Look at `planche-plans.jpg` and `planche-accroche.jpg` (contact sheets of the shots and of the hook), then at every frame in `plans/` and `accroche/`, in one go. Read `REFERENCE-brut.md`: cuts per minute, shot lengths, busiest seconds, tempo, share of cuts on the beat, voice and words.
4. Very few cuts and a lot of motion: the reference moves on through transformations and continuous camera moves (a "no hard cut" grammar). More than 60% of cuts on the beat: the edit is synced to the music.
5. Cost: nothing without `--whisper`; a few cents with it.
6. If the `watch` skill is installed, it can add to the analysis (caption-based transcript, detailed report), without being modified. It is never required.

### 2. Write `REFERENCE.md`

| Section | What to note |
|---|---|
| Source | Link or file, author, duration, format (16:9, 9:16), part kept |
| Structure | Shot by shot: timecode, duration, what is seen, what is heard; number of shots, average shot length, cuts per minute |
| Hook | The first 10 seconds frame by frame (`planche-accroche.jpg`): which device (promise, question, stakes, demo first) |
| Visual grammar | Shot types (map, giant words, interface, figures, carousel...), transitions (name them after `transitions.md`), camera moves, depth (2D, fake 3D) |
| Typography and palette | Font families (weight, case), colors picked from the frames (approximate codes), backgrounds (dark, light, gradient) |
| Signature effects | The 3 to 6 effects that make the style (e.g. an ad for a payment app: dark map with markers, giant "brand" words, white flash then logo, 3D carousel around the logo, "0N / 07" feature cards, blurred counters on a light background, sunburst end screen) |
| Sound | Voice (male or female, deep or light, pace in words per second), music (tempo, energy, peak moment), sound effects (where and which) |
| Music video | How cuts sync to the rhythm: cuts on beats, on bars, on the chorus |
| To reuse | The grammar kept for our project, line by line |
| Not to reuse | The reference's logo, images, music, text, characters; anything that would make it recognizable |

### 3. Legal rule

The reference is inspiration: we reuse a grammar (pacing, types of effects, structure), never a work. Do not download or reuse its music, images or text in our video. Do not remake a third-party video shot by shot for another brand.

## B. Brand guidelines

### 1. Accepted formats

Brand guidelines PDF, images (boards, logo), logo files (SVG, PNG, exported AI), website link (HyperFrames capture: `npx -y hyperframes@0.8.143 capture <url> -o ./capture --json` returns colors and fonts), Figma (the HyperFrames `figma` skill), or a plain description from the user.

### 2. What we extract: `BRAND.md`

| Section | Content |
|---|---|
| Colors | Primary, secondary, accent, light and dark backgrounds, text; exact hex codes; roles ("gold = figures and keywords") |
| Fonts | Headings, body, figures; weights. If a font is paid or cannot be found: the closest free equivalent (Google Fonts), flagged to the user. Always as local files (`scripts/polices_locales.py`) |
| Logo | Official file used (never redrawn without consent; redrawing or background removal = tool chosen at step 5), light and dark versions, clear space, minimum size, misuses (distorting, recoloring) |
| Tone | Register (corporate, warm, energetic), vocabulary, tagline |
| Specifics | What the user asked for on top (an effect, a scene, a constraint) |
| Off-limits | What the guidelines forbid; what the brand forbids (for example mentioning another brand of the same user) |

### 3. Precedence

Brand guidelines > reference > theme. The guidelines set colors, fonts and logo; the reference sets grammar and pacing; the theme fills in what is missing. `frame.md` (HyperFrames) is rewritten from `BRAND.md` after `build-frame.mjs`.

### 4. Default guidelines (when none are supplied)

- The guidelines of the brand described in `profile/README.md`, if it is there.
- Otherwise: ask the user; failing that, the chosen theme sets the palette and fonts, and the work plan says so.
