# Toolbox

Setup and Capture are needed for every film. Everything after them is on offer: use what serves the idea and leave the rest. How to write, check and render HyperFrames lives in the upstream skills; load them rather than restating them. Every command here has its upstream source in `docs/SOURCES.md`.

## Setup

- **Skills.** Load `/hyperframes` first, then `/hyperframes-cli` and `/media-use`, from `./.agents/skills` or `~/.agents/skills`. If one is missing, run step 2 of `INSTALL-PROMPT.md` (asking the user first) and read the new skills straight from disk. A new Codex session is needed only if `$` skill names still do not show up (`npx hyperframes skills check`).
- **Launcher.** Every `npx hyperframes <command>` here means the launcher form from `/hyperframes`, `node "<SKILLS>/hyperframes/scripts/plugin-cli.mjs" <command>`, run inside the project folder. Codex has no TTY, so pin the release with `--cli-version <exact-version>` as `/hyperframes-cli` references/unattended.md says. Never run a project's own scripts instead.
- **Doctor.** Run `npx hyperframes doctor --json` and gate on `.ok`. If FFmpeg or FFprobe is not ok, give the user its hint. If Chrome is missing or will not start, run `npx hyperframes browser ensure` (or set `HYPERFRAMES_BROWSER_PATH` to an installed Chrome).
- **Sign-in.** Run `npx hyperframes auth status` before you ask about music. Signing in to HyperFrames is free and gives HeyGen's music catalog (10,000+ tracks), asset search (75,000+ images) and 3 minutes of Voice Turbo a month (`/media-use` "Sign in"). Sound effects need no account.

## Capture

```bash
npx hyperframes capture <url> --json -o launch-video/<slug>/capture-01
```

- A non-zero exit, JSON `ok: false`, or a `BLOCKED.md` in the output folder means the capture failed. Build nothing from it and take no brand or design data from its partial files.
- Exit 0 is not success on its own: require this run's `ok: true`, no `BLOCKED.md`, and material usable for a film. "very little text content" with an empty asset catalog is unusable even with `ok: true`.
- Retry into a fresh folder (`capture-02`, `capture-03`), never into a failed one. For a slow page raise `--timeout` (navigation) or `--capture-budget` (work after navigation).
- After three failed attempts, tell the user what the JSON said (`lastPhase`, warnings), ask once for screenshots or a screen recording and the product's own one-line description, and build only from those.
- The successful capture folder is a normal HyperFrames project: build in it. The user's files go in its `assets/`. A video plays as a `<video>`, muted unless `data-has-audio="true"`.
- The capture saves `screenshots/full-page.png` and `scroll-*.png`, `extracted/visible-text.txt`, `extracted/tokens.json`, `extracted/design-styles.json`, the logos and the site's images. A `logo-*.svg` name is a guess: open it and confirm it is the mark. No usable logo: `npx hyperframes media-use resolve --type logo --intent "<brand> logo" --project <dir>`.

## Story and look

- `/hyperframes` references/types/launch.md: real UI, never a mockup; isolate the action; the end card. Its story shape (hook, tension, reveal, proof, payoff, claim, end card) is one option, not a form to fill.
- references/spec.md turns adjectives into numbers and keeps the "BANNED by default" list of generated-looking defaults.
- references/look.md "From a reference": take a reference's grammar, never its content; compare with `npx hyperframes snapshot --at <t,...> --against <ref.mp4>`.

## Motion

- **HyperFrames:** references/motion.md (timing, eases, springs, stagger) and references/runtimes.md (GSAP inside HyperFrames). For any GSAP detail, read the full reference that ships with the CLI: `npx hyperframes docs gsap`.
- **Registry:** about 450 ready-made blocks and components (transitions, kinetic type, 3D, camera moves). Search before you hand-build any named effect: `npx hyperframes catalog --query "<the move>" --json`, then `npx hyperframes add <name> --json` (`/hyperframes-registry`).
- **HeyGen's motion skills** (installed by `INSTALL-PROMPT.md` step 2): `motion-doctrine` (how a multi-scene film reads as one continuous camera move: the vector law, carriers, causal motion, and a seam gate script), `cut-the-curve` (five velocity-matched seams: zoom-through, inverse zoom-through, cut-the-curve, waterfall cut, rack-focus blur-cut, plus the waterfall entry and the nudge curve) and `seam-craft` (the render mechanics of a clean seam, including the fix for a white flash at a cut). HeyGen wrote them for its own films and they call themselves law. Here they are a toolkit: use their craft where it serves your idea, and skip the continuous-move doctrine when the film is built on hard cuts on the beat.
- **LottieFiles' `motion-design`** (installed by `INSTALL-PROMPT.md` step 3): timing and easing tables, choreography, Disney principles, emotion and narrative. Render with HyperFrames; skip its suggestion to export through another tool.
- **Motion library:** `~/astra-motion-library/`, built only when the user asks (`motion-library.md`).

## 3D, Lottie and generated material

- **Real 3D:** `/hyperframes` references/types/3d.md. Three.js, WebGPU, p5 or canvas draw from `e.detail.time` in an `hf-seek` listener (references/runtimes.md). Heavy scenes can stall on software GL: see `finish.md` "If something breaks".
- **Lottie and dotLottie** animations: references/runtimes.md.
- **Images:** `npx hyperframes media-use resolve --type image --intent "<what you need>" --project <dir>` searches HeyGen's assets when signed in, then falls back to local mflux and Codex image generation if installed; `npx hyperframes media-use generate --type image` generates with HeyGen. Generate textures, objects and backgrounds only, never a product screen, a logo or a result.

## Sound

- **Music source:** the user's own track first. Otherwise the catalog (free sign-in): `npx hyperframes media-use resolve --type bgm --intent "<genre, energy, tempo>" --candidates --project <dir>`. Listen to the shortlist and compare the top two with `npx hyperframes audio <track> --only sections,onsets,moments --json`. Enter at a strong bar, never a quiet intro. Never write music in code.
- **Cut to it:** add it as an `<audio>` with `data-timeline-role="music"` and run `npx hyperframes beats --json`. Trust the beats only on rhythmic stretches (`bpmConfidence`); on calm music cut on sections and onsets. A move that lands on a hit starts 40-190 ms early, and the hit itself is a 0 ms set (`/hyperframes` references/film.md "On music").
- **Effects** only where something visible happens: `npx hyperframes media-use resolve --type sfx --intent "<sound>" --project <dir>` (free from Openverse and the bundled library). Line up each effect's first strong transient one frame after its picture, keep hits 3-6 dB over the bed, rotate takes of a repeated sound, no synthesized tones (references/sound.md).
- **Mix:** `npx hyperframes normalize-audio --target <music-id> --write`; keep true peak at -1 dBTP or lower and the mix near -16 to -14 LUFS. Fades, ducking and a final limiter: `/media-use` references/mixing.md.
- **Voice**, only if the user asked for one: `/media-use` references/tts.md (a HeyGen voice, or the free local Kokoro). The screen never repeats a spoken sentence word for word.

## Paid HyperFrames Pro skills

- `/reverse-any-video` remakes a video the user has the right to use; `/style-sampling` makes an episode in one of five named styles. Both run on the user's own HeyGen plan.
