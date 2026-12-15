# House rules

These hold for every piece. Playbooks add rules for their piece type. They never relax these.

## Render contract

- Piece code lives in build/scene.js (an ES module) and build/scene.css. build/scene.html is the engine's fixed shell: the layer markup plus the links to those two files. Never edit scene.html; the piece lives in scene.js and scene.css.
- `window.seek(t)` paints the frame at t seconds and is a pure function of t. Set every animated property absolutely on every call, because the renderer stripes frames across eight workers and re-shoots single sub-frames out of order.
- `window.READY` resolves once fonts, images and the first frame are ready. stage.js `boot()` handles it.
- Banned in render code: `Math.random`, `Date`, `performance.now`, `setTimeout`, `setInterval`, `requestAnimationFrame`, CSS transitions, CSS animations, state carried between frames, and network requests. Use `rng(seed)` for constants drawn once at load, and `hash1(i, seed)` or `noise1(x, seed)` for anything that varies over time.
- Every asset lives in build/ and loads over the local server: fonts through brand.json, images through `boot({ images })`. No CDN fonts, no remote images.
- Text lives in the DOM, where it gets real font rendering and font features. Canvas layers carry grain, particles, bloom and generative work.
- Never put `will-change` on anything the camera scales (it rasterizes text and blurs it). Never use CSS `transition` or `animation`.
- Give every element that must be read, and every logo and CTA, a `data-key`. qa.py safezone checks those rects every 0.25 s. Canvas scenes call `keyRect(key, x, y, w, h)` during draw.
- Hard cuts go in `timeline.cuts` so motion blur never smears across them.
- Anything keyed to the frame index (grain plates, exposure on twos) uses stage.js `frameOf(t)` (it rounds, wraps loops and handles the legacy forward shutter), never `Math.floor(t * fps)`. Centered motion-blur samples straddle the frame time, and floor would split one frame across two indices.
- Give `#art` an opaque background plate whenever grain uses an overlay blend. Over a transparent `#art`, a transformed `#camera` isolates the blend and lifts the background into a grey veil.
- Keep the fixed layer markup from the starter scene: `#stage > #camera > #art, #grain, #type`, with `#vignette` outside the camera. Only `#camera` moves for camera work, and grain never crosses text.
- `render.py check` must pass before anything else gets rendered.

## Banned looks (the AI-video tells)

1. A centered title on a gradient as the opening frame.
2. Everything fading in. Opacity-only entrances are for small secondary elements. Primary elements enter with movement, a mask or a morph.
3. A slow fade up from black on social pieces, or a hook that opens on finished text. The hook builds in fast (eyebrow first, headline word by word on springs, the artifact or UI rising in), shows its first mark within 0.15 s and is fully legible by about 1.0-1.3 s. The Feed thumbnail comes from poster_t, a finished frame (default 1.5 s for meta-ad), never from frame 0.
4. Corner labels, frame borders, fake HUD chrome or decoration with no job.
5. Glows, gradients and drop shadows on UI chrome. Fix contrast with value and colour, never with a shadow.
6. Generic particle bursts, rising embers, bokeh orbs, lens flares.
7. Overshoot on everything. The playful spring is for mascots, stickers and celebrations only.
8. Linear slides: constant-speed moves that start and stop abruptly. Continuous drifts are the only linear motion allowed.
9. Dead time in ads: more than 4 s with nothing new on screen. Church holds are reading time, not dead time.
10. Typewriter reveals on anything longer than four words.
11. Spinning, flipping or 3D-tumbling logos. Logos with glows, strokes or shadows.
12. Camera shake or hit flashes in church rooms.
13. Stock icons as heroes, emoji piles.
14. Glitch or RGB-split transitions without a story reason.
15. Key content outside the safe rect, or a format made by cropping another format.
16. Invented chrome the user did not approve: corner labels, scene or chapter numbers, timecodes, version stamps, fake metadata strips, progress bars. Approved copy (an eyebrow label) carries data-key. `qa.py lint` warns on the rest. Phone and website mock-ups that show times or counters inside the frame edge can opt out with data-qa-ok="chrome" on the mock-up container.
17. Chat threads and scrolling lists clip on purpose: mark the scroll view `data-qa-ignore="clip"` so `qa.py text` reads the clipping as intended.

## Look rules

- One display face and one body face from the brand kit, plus the kit's annotation face only where the kit allows it.
- One accent colour per piece. Value contrast (light against dark) carries hierarchy before colour does.
- One focal point per moment. If two things move, one leads and one follows.
- Compose on a grid, asymmetric by default. Center only on purpose.
- Compose every format for itself with `pick()`. 9:16 fills its safe band (wasted space reads as unfinished). 4:5 keeps logo, headline and faces inside the centre 1080x1080.
- Ads: something new on screen every 2 to 4 s. Church screens: one thing to read at a time.
- The logo signs the end. Clear space at least one bug height. Size at least 120 px for the full lockup, 24 px for the bug.

## Type and reading time

Hold time counts from the moment a card is fully legible: its entrance spring has settled within 2% and its opacity is at least 0.95.

| Context | Minimum hold | Sizes (on the short side of the frame) |
|---|---|---|
| Social ads (older audiences) | the larger of 2.0 s and 0.5 s + words / 3 | headlines 88-128 px on 1080; anything that must be read at least 42 px; nothing under 28 px |
| Church screens (1080p) | the larger of 1.5 s and 0.5 s + words / 2.5; scripture and key cards 2.0-2.5 s | scripture 48-72 px; references at least 26 px; names at least 24 px |
| End cards | at least 2.5 s | CTA readable at 360 px wide |
| YouTube lower thirds | 4-6 s | name at least 48 px, title at least 30 px on 1080 (double on 4K) |

- Sentence case for headlines. ALL CAPS only where the brand allows (the brand name, small eyebrows, small tracked labels).
- No widows in headlines (a lone word on the last line). Rebreak by hand with `<br>` per format.
- Only one line animates at a time when reading matters.

### Captions (voice-led pieces)

- Captions come only from `vo`: voice.py builds the cards from the word timings and stage.js draws them. Never type a caption or a caption time by hand.
- At most 2 lines and at most 42 characters a line (32 preferred). `punch` is tighter: 24 a line, and a single line up to 18.
- 1.0-3.0 s per card, at least 0.7 s on screen, at most 17 characters a second.
- Consecutive cards touch or sit at least 4 frames apart.
- Hard breaks after `.` `?` `!`. Soft breaks after `,` `;` `:` or before and/but/so/because, once a card is at least 60% full.
- The scene's own type keeps clear of the captions: lay out in `freeRoom()` and keep the type floors above.
- A word-synced hit lands 2 frames before its word: `voWord(id, n).start - 2 / FPS` (motion-craft.md, Word-synced motion).
- `qa.py captions` checks the cards, the word sync and that on-screen text is spoken at its beat.

## Contrast and safety

- Text contrast of at least 4.5:1 under 48 px and at least 3:1 above it. Measure on rendered pixels, not hex values: video compression and grain shift them.
- No more than three flashes in any one second (WCAG 2.3.1). No full-frame white flashes in church rooms.
- Captions and on-screen words carry the story with the sound off on every social piece.

## Lottie

- Lottie is for illustration and character motion. Type, UI and brand marks stay code, and the logo is always the kit's own file (references/lottie.md).
- A Lottie comes in only through `capture.py lottie` and plays only through `await lottie()` from lib/lottie_lane.js. Never `loadAnimation`, `play()` or `autoplay`.
- Lottie colours are always remapped to brand tokens with an explicit `--map`. A raw LottieFiles palette never ships, and `--map auto` is only a suggestion.
- Every Lottie's licence is logged in docs/sources.md before delivery: source URL, author, licence as the page states it, and date. "licence unknown" is resolved before delivery, never shipped.
- In Meta ads, avoid checkbox imagery: a check never sits in a square box unless intake confirms against Meta's current policy that it is fine (styles.md, Native UI). Use a round badge, or no box.

## Sound

- Score and SFX come from score.py, locked to timeline.json. Every SFX belongs to a visual event, 12 to 20 dB under the music, and never wall to wall.
- Which bed for each piece: references/sound.md (Which bed). Ask the user before spending credits.
- Voice: drafts in the speaker's own ElevenLabs clone, after `voice.py estimate` and the user's yes on the credits; the final from the speaker's own recorded take (`voice.py take`). score.py's voice bus ducks the music under it. A clone of a person's own voice, made with their consent (the user or a teammate), may voice their pieces. Never imitate anyone else's voice. Details in sound.md, Voice.
- Loudness: -14 LUFS for social and YouTube, about -16 LUFS for church rooms. True peak -1.0 dBTP.
- Church rooms get legato swells, never hits. Details in sound.md.

## Files

- Deliverables at the project folder top. Pipeline in build/. Renders in build/out/ (ignored).
- A new piece never copies from or edits an older project folder. Read older projects for ideas only. Revising the same piece in place (its v2) is fine: keep the previous scene files in build/_v1/. The one exception is a pre-skill scene re-rendered through a `legacy` block, which is copied into a new project (troubleshooting.md, Legacy scenes).
- Every approval the user gives goes in the Approvals log in docs/brief.md, with the date.
