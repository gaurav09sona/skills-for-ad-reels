---
name: marketing-short-video
description: Script and produce vertical short videos (Reels, TikTok, YouTube Shorts) at agency level, with voiceover, music, sound effects, burned-in captions, branded motion graphics and a poster cover. Use when the user asks for a reel, a TikTok, a short, a video post or a voiceover video.
---

# Short video

Target 20-40 seconds. Narration speed is ~2.5 words per second, so 50-100 words (about 45 words for 20s).

## Quality bar: agency production, always
Every reel is an agency-level production. That is the default, not an upgrade the user has to ask for.
- **Directed scene, always**: you write the Remotion scene yourself (`scene.tsx` in the post folder). Quick mode (`video_render` with `slides`) only when the user explicitly asks for it.
- **Shot list mandatory** in script.md before producing anything (section 1).
- **A different layout per beat**: big number, list building up, a diagram that draws itself, a quote, a photo with a moving crop. Never the same centered sentence twice.
- **Hook in the first 2 seconds, visual and spoken**: the first frame already shows the hook's focal element and the narration states the payoff or the tension in its first sentence.
- **The opening is the most dynamic part of the reel**: frame 0 is already mid-motion (elements flying or slamming in, kinetic type with overshoot, a camera push or whip, quick cuts of 0.5-0.8s), with several things changing in the first 3 seconds. Never open on a static poster with a photo and a title: that reads as the cover reused. **Dynamic is not shaky**: no camera shake, jitter, wobble or spinning elements; every move is clean and intentional (one punch-in, a slide, a pop with a small overshoot, a focus pull), and the frame is stable between moves. Shaking reads as chaos. The cover is its own composition and must not look like the first frame.
- **Transitions between beats** (`TransitionSeries` with `fade`, `slide`, `wipe`, or a match cut on a shared element). No hard cut to an empty frame.
- **Depth**: layers (background, mid, foreground), blur on the back layer, parallax between layers.
- **Micro-movement**: everything settles but never freezes dead (slow drift, `noise2D`, gentle `KenBurns`), without constant wobble.
- **Own icons and diagrams in SVG**: Lucide line icons for generic concepts, brand diagrams (flows, nodes, the user at the center) drawn in custom SVG with `DrawPath` / `evolvePath`.
- **Preview loop until it is right** (section 5): preview, fix, preview again. Do not render a reel that still has a known flaw.

## Autonomy
Production decisions are yours: track, sound effects, image model, Google Fonts for details, layouts, transitions. Do not present options for them; decide and record the choice in script.md.
- Stop only once: show the user the script and the shot list together.
- After the user's ok, go all the way to the final video (voice, captions, images, music, effects, scene, previews, render, cover, final checklist) without asking for confirmation at each step.
- Ask again only if something blocks you (a missing key, a failing provider, a brand rule you cannot satisfy).

## 1. Script and shot list (save to script.md, show to the user)
```
HOOK (0-2s): <spoken line>            | on-screen: <max 8 words>
POINT 1: <spoken>                       | on-screen: <max 10 words>
POINT 2: ...
PAYOFF/CTA: <spoken>                    | on-screen: <max 8 words>
```
- The hook states the payoff or the tension in the first sentence. No intros.
- On-screen text is shorter than the narration; it reinforces, not repeats.
- One beat per idea (4-8 beats).

**Shot list** (mandatory, in script.md, shown with the script): for each beat write the layout, the one focal element, the depth layers, what moves and on which spoken word, the icon or diagram, and the transition out. Every beat gets a different layout.

## 2. Voice and captions
Images and the fallback voice come from the **Replicate MCP** (the voice from ElevenLabs when `voice.md` records one there). Output links expire in about an hour, so save every output right away with `asset_download`.

How to call it:
- Official models (`google/*`, `minimax/*`): `create_models_predictions` with `model_owner`, `model_name` and `input`.
- Community models (`openai/whisper`): `get_models` to read `latest_version.id`, then `create_predictions` with `version` and `input`.
- If the prediction comes back `starting` or `processing`, poll `get_predictions` with its `id` until `succeeded`. The file URL(s) are in `output`. If the call times out, check `list_predictions` before retrying: the prediction may already exist.

1. **Voice**: use a voice from `brand/voice.md` (section Voiceover). When it lists several approved voices, rotate between them (do not repeat the previous reel's voice unless the brand asks for one fixed voice) and record which one each reel used. To add a voice, search `creative_list_voices` for native voices of the brand language that match the voice.md description, generate, check the take with a transcription (pronunciation of key terms), and add it to the list. If there is none, run `minimax/speech-02-turbo` with the narration as `text` (`<#0.3#>` adds pauses between beats), a native `voice_id` for the brand language (the list is in the model readme: `get_models_readme`; e.g. `Portuguese_ReliableMan`, `English_Trustworth_Man`; old ids like `Deep_Voice_Man` fall back to English) and `language_boost`. Record the choice in voice.md. `asset_download` with `name: "voice"` gives `assets/voice.mp3` and its duration; adjust text or `speed` until it fits the target length.
   - **Pronunciation**: terms with a fixed pronunciation are listed in the Pronunciation section of `voice.md` (e.g. "IA" spoken as the letters I-A, never as the word "ia"). Write them in the text sent to the voice model with the spelling recorded there; captions and on-screen text keep the normal spelling ("IA"). Keep the pronunciation the same across every reel. The right spelling can differ per voice (one voice reads "I.A." in English, "ai ei"): use the per-voice spelling in voice.md and, for a voice with none recorded, test first. **Check every take**: transcribe it and look for the term read in another language (for "IA" in Portuguese, Whisper writes "IEI" / "AI EI" when the voice said it in English); if so, switch the spelling and regenerate before using the take.
2. **Captions**: `captions_generate` with mode `estimate` and the narration `text` (free). For exact timing, run `openai/whisper` with the voice URL as `audio` (before it expires), then `captions_generate` with mode `segments`. The scene uses these timings to sync motion to the words.

## 3. Images
- Default model: **`google/nano-banana-pro`** on the Replicate MCP. Not `flux-schnell` or other fast models as a default.
- Check the model's input schema before using it (`get_models` → `latest_version.openapi_schema.components.schemas.Input`). At the time of writing: `prompt` (required), `aspect_ratio` (`"9:16"` for reels), `resolution` (`1K`/`2K`/`4K`, default `2K`), `output_format` (`png`), `image_input` (up to 14 reference images, e.g. a brand photo uploaded with `media_upload` to restyle or extend it).
- Every prompt ends with the style phrase from `visual.md`, the same across the whole reel (same light, palette, lens), and asks for no text in the image.
- Real brand photos from `brand/assets/photos/` beat generated images for people and places.
- Save each output right away with `asset_download` (`name: "bg"` gives `assets/bg-01.png ...`), then **read every image before using it**: no text, letters or watermarks, no deformed hands or faces, nothing from the Avoid list in `visual.md`, on the brand palette, room for the on-screen text. Regenerate any image that fails.

## 4. Music and sound effects (Epidemic Sound MCP)
Music and effects come from the **Epidemic Sound MCP** (needs the user's paid Epidemic subscription). If it is not connected, say so once and keep the reel with voice only; never use music from anywhere else (copyright).

You choose the track and the effects on your own. Do not present options to the user.
1. **Music**: the soundtrack carries the brand as much as the visuals, so choose it with care. Read the Sound section of `brand/voice.md` and the reel's theme, run 2-3 searches and weigh at least 5 candidates (mood, BPM, a melodic identity, no long intro, no big drop) before picking one. `SearchRecordings` with its mood, genre and BPM, no vocals, and a duration close to the reel. Pick the one track that best fits the Sound section and the theme (prefer a steady pulse that leaves room for the voice; skip tracks with a long intro or a big drop). If a track from "tracks used" fits, reuse it: consistency helps the brand.
   - To fit the length: `EditRecording` with the target duration (reel length + 1s), poll `PollEditRecordingJob` until `COMPLETED`, then `DownloadRecordingEdit`. If editing is unavailable or fails, download the full track with `DownloadRecording` and let `<Music>` trim (`trimStart`) and fade out.
   - `asset_download` the returned URL with `name: "music"` right away.
2. **Effects**: 2-5 per reel, only on beat changes and key reveals, chosen to match the Sound section. `SearchSoundEffects` with short terms in English ("soft whoosh", "ui click", "subtle hit", "pop") and short durations; `DownloadSoundEffect` (MP3); `asset_download` with `name: "sfx-whoosh"`, `"sfx-click"`... Reuse one file for repeated transitions.
3. **Record** in script.md the track (title, artist, Epidemic id, and the reason in one line) and each effect (title, id, where it lands, and the reason in one line). Add the track to "tracks used" in voice.md. Remind the user that the Epidemic subscription must cover the account that publishes the reel.

**Mix rules** (previews are silent, so follow them by number):
- The music must be clearly heard from the first to the last second, under the voice, never as a faint bed. Right after downloading, normalize `assets/music.mp3` to the voice level (`ffmpeg -i music.mp3 -af loudnorm=I=-16:TP=-1.5:LRA=11 music-norm.mp3`, then replace it). Then use `volume` 0.35-0.4 with `duck` 0.5: about 8 dB under the voice in the pauses, intro and outro, and about 14 dB under while the voice speaks.
- Voice always on top. Check it in the render: measure a speech stretch and a music-only stretch with `ffmpeg -ss <a> -to <b> -i final/reels.mp4 -af volumedetect -vn -f null -`; the music-only stretch should sit 6-10 dB under the speech stretch. Quieter than that, raise `volume`; louder, lower it.
- Effects 0.3-0.6, short, landing 0.05-0.15s before the word or cut they mark (`offset={-0.1}`).
- No effect on every word; silence between beats is fine.
- Music fades in (0.5s) and fades out with the last line (1-1.5s).

## 5. Directed scene
**Identity.** The brand has two visual identities (see `brand/visual.md`): **dark** (`brand/theme.json`, the default) and **light** (`brand/theme-light.json`). Pick one per reel when you write the shot list (the user's choice wins; otherwise keep dark, or alternate when the user is testing light) and record it in script.md. Pass the same `identity` to `video_preview`, `video_render` and `cover_render`; it swaps colors and logo, and the scene reads it as `theme.mode`. Generate the images with that identity's style phrase.
- Write scenes with theme tokens only, so they work in both identities: `brand.background`, `brand.surface` (cards, panels), `brand.foreground`, `brand.muted` (secondary text), `brand.accent` / `brand.accent2`, `useAccentGradient()`, and `tint(brand.background, alpha)` for overlays on photos. No hardcoded `#141414`, `rgba(255,255,255,…)` borders or black shadows: use `tint(brand.foreground, 0.15)` for borders and `tint(brand.background, …)` for shadows and vignettes.
- In light, text never goes on the original mint `#1FFECA` or blue `#019AFD`; those stay in big decorative fills. Check contrast in the previews.

Read `brand/visual.md` and the theme file of the chosen identity first. Start from `remotion/examples/scene-example.tsx` in the agent-marketing repo, copy it to `<post>/scene.tsx` and change it as much as the shot list needs. Nothing in the example is mandatory.

**Contract** (also in the `video_render` description):
- `export default` a React component. Props (`SceneProps`): `theme`, `handle`, `audio`, `captions`, `durationInSeconds`, `assets`, `data` (the JSON you pass in the tool call).
- Duration is the voiceover length plus a short tail; override with `export const durationInSeconds = 18` or `export function calculateDuration(props)`.
- Imports: `react`, `remotion`, `@remotion/transitions/*`, `@remotion/shapes`, `@remotion/paths`, `@remotion/noise`, `@remotion/google-fonts/*`, and the kit `@studio/kit`.
- Post files load with `staticFile("assets/bg-01.png")`. Brand photos: copy them into `assets/` or pass them through `data`.

**Kit** (`@studio/kit`), use what helps:
- `<BrandFrame captions={{ variant: "word" }}>`: brand background, logo + handle, voiceover and captions. Turn parts off (`header={false}`, `captions={false}`, `audio={false}`) when the scene draws its own.
- `useBrand()`: colors (`background`, `foreground`, `accent`, `accent2`) and `fonts.sans / fonts.serif / fonts.mono`. Fonts named in theme.json `fonts` load automatically; load extra Google Fonts for details with `@remotion/google-fonts/*`.
- Timing: `useCue("dois")` gives the frame where the narration says it; `cue(captions, phrase)` gives seconds; `<Beat at={seconds} duration={seconds}>` places a section; `useSeconds()` converts.
- Motion: `useEnter(delay)`, `useProgress(from, to)`, `ease`, `stagger`, `<Reveal>`, `<WordReveal highlight={[...]}>`, `<CountUp>`, `<KenBurns>`, `<DrawPath>`, `TransitionSeries` with `fade`, `slide`, `wipe`; shapes and paths for diagrams; `noise2D` for organic movement.
- Audio: `<BrandFrame music="assets/music.mp3">` (or `music={{ src, volume, duck, trimStart, fadeOut }}`), or `<Music>` directly; `<Sfx src="assets/sfx-whoosh.mp3" cue="dois" offset={-0.1} volume={0.45} />` or `at={seconds}` for effects tied to an animation rather than a word.
- Icons: `<Icon name="message-circle" size={160} draw={{ cue: "dois", duration: 0.8 }} />` draws a [Lucide](https://lucide.dev/icons) line icon stroke by stroke; `pop={{ at: 1.2 }}` springs it in; `color="accent" | "accent2" | "foreground"`, `gradient` for the accent gradient. `<IconBadge name="table" />` puts one on a translucent accent disc (lists, cards). Names are kebab-case from lucide.dev; a wrong name fails in the preview with close suggestions.
- `SAFE`: areas covered by the app UI (top 220px, bottom 400px, sides). Keep text inside.

**Preview loop.** `video_preview` with `at` = 0.5s and 1.5s (the hook), the middle of each beat and a frame inside each transition. Read every PNG it returns and check it against the final checklist (section 7). Fix `scene.tsx` and preview again until every frame passes. Compile and runtime errors come back with file and line; fix and retry.

**Render.** `video_render` with `scene: "scene.tsx"` and the same `data`. It writes `final/reels.mp4`.

## 6. Cover (always)
Every reel gets a cover: it is what shows in the profile grid and before play. Add `export const Cover` to `scene.tsx` (same props, static) and run `cover_render` with the same `data`; it writes `final/cover.png`, and `post_submit` sends it as the Instagram Reel cover and the Facebook/LinkedIn/YouTube thumbnail.
- The hook as a poster: 3-7 words in big display type, one focal visual (generated image, brand photo, icon or brand diagram), the logo. No captions (they are hidden automatically), no small text.
- Everything that matters inside `COVER_SAFE` (y 240 to 1680): the grid crops the cover to the middle 3:4.
- Always a dedicated `Cover`, not a reel frame.
- Read the PNG before showing it; fix and render again.
- TikTok does not take the cover through the API: tell the user to pick it in the TikTok app.

## 7. Final checklist (before showing anything to the user)
Run it on the preview frames, the rendered video and the cover. If any item fails, fix it and check again before showing.
- All text inside `SAFE` (cover: inside `COVER_SAFE`).
- Nothing over the captions.
- One focal element per frame.
- Voice always above the music, and the music clearly audible the whole way (measured as in section 4; no effect masking a word).
- Cover readable in the profile grid: the middle 3:4 crop still reads at thumbnail size.
- Hook visible and spoken in the first 2 seconds; every beat with its own layout; transitions between all beats.
- No image with text, artifacts or off-brand elements.

## 8. Craft rules
- On-screen text never repeats the caption word for word. Captions carry the narration; the picture carries the idea (number, keyword, diagram).
- One focal element per frame. Lots of negative space.
- Motion lands on the spoken word (`useCue`), then settles into micro-movement. No constant wobble.
- Typography with hierarchy: headline in the serif or display font, labels and numbers in mono, captions in sans.
- Brand graphics (lines, nodes, panels, numbers drawn in code) before stock photos. AI images only without text in them, and checked before use.
- Icons carry the idea, not decoration: at most one main icon per beat (a chat bubble for repeated questions, a table for spreadsheets), drawn or popped in on the spoken word, then still. Same stroke weight and color family across the reel. Lucide for generic concepts; brand-specific ideas (flows, the user as a node, connections) as custom SVG with `DrawPath` / `evolvePath`. No emoji, no mixing icon styles.
- Logo on a clean background, never over a busy photo.
- Natural voice pace; if the narration needs speed above ~1.2 to fit, cut words instead.

## 9. Show and submit
Show the user `final/reels.mp4` (absolute path; open it if you can), `final/cover.png`, a few preview frames and the choices recorded in script.md (track, effects, image model). Short caption that adds context + CTA + hashtags (marketing-copywriting), save with `post_update`, then `marketing-publish-approval`. For YouTube, set `custom_content.youtube` to a title-like first line.

## Quick mode (only when the user asks)
`video_render` with `slides` (on-screen text + optional `image` per beat), `audio: "assets/voice.mp3"`, `captions: "assets/captions.json"`, `handle`, optional `music: "assets/music.mp3"` (ducked under the voice, `musicVolume` default 0.22). Durations fit the audio automatically. Backgrounds: brand photos from `brand/assets/photos/` (absolute path) or `google/nano-banana-pro` with `aspect_ratio: "9:16"`, following section 3, saved with `asset_download` (`name: "bg"`). The cover is still required: write a small `scene.tsx` with only `Cover` (and `export default` the same component) and run `cover_render`.

## Notes
- No copyrighted music: platforms do not let the API add trending sounds. Music and effects only from Epidemic Sound (licensed through the user's subscription), burned into the MP4.
- Without voice, set the duration in the scene (`export const durationInSeconds`) or pass `durationInSeconds` per slide in quick mode.
- Re-render after any change; it overwrites the output.
