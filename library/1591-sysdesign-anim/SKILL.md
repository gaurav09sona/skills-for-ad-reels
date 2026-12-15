---
name: sysdesign-anim
description: Create animated system-design explainer videos in a KodeKloud-inspired style (near-black canvas, neon line-art component icons, hand-lettered caps titles, tinted cards, packets travelling along thin arrows) using Manim Community Edition plus the bundled `sdanim` helper library. Use when the user wants to animate or visualise a system-design / DevOps / cloud / networking concept (load balancing, caching, sharding, queues, CDNs, replication, rate limiting, microservices, Kubernetes, request flow, CAP, etc.), make an explainer video or GIF of an architecture, or asks for "KodeKloud style" / "system design animation" / "sdanim".
---

# sysdesign-anim

Turn a system-design idea into a short, narrated-looking Manim video in a recognisable
*neon line-art on black* style. The skill bundles:

| Path | What it is |
|---|---|
| `sdanim/` | Python library: theme, icons, connectors + packet animations, layouts, base scene |
| `examples/` | Complete, rendering scenes to copy from (`load_balancer.py`, `load_balancer_narrated.py`, `cache_aside.py`, `read_replicas.py`, `gallery.py`) |
| `references/teaching.md` | **How to explain** (KodeKloud + 3Blue1Brown teaching methods): lesson arc, techniques, clarity check, per-topic hooks/analogies/numbers. **Read before writing any script.** |
| `references/style-guide.md` | The visual language: palette roles, typography, motion, pacing. **Read before designing a scene.** |
| `references/api.md` | Every helper with signature and example. **Read before writing code.** |
| `references/recipes.md` | Storyboards for ~15 common system-design topics. Check it for the topic at hand. |
| `sdanim/voice.py` | Narration: `NarratedScene` + `say()`; AI voiceover synced to the animation |
| `.venv/` | Python 3.12 venv with manim 0.22, manim-voiceover, edge-tts and `sdanim` installed (editable) |

Skill root: `~/.claude/skills/sysdesign-anim` (on Windows `C:/Users/<you>/.claude/skills/sysdesign-anim`).

## Workflow

1. **Plan the explanation.** Read `references/teaching.md`. Share a short outline with
   the viewer's starting knowledge, one question they should be able to answer by the end,
   a likely wrong guess, the evidence that will resolve it and a new case to try.
   Choose a lesson shape to fit the question. See `examples/cache_aside_narrated.py`
   for an experiment and `examples/load_balancer_narrated.py` for a design decision.
2. **Draft, challenge, then storyboard.** Write the narration before code. Give the
   viewer a reason to care, trace one concrete event, then stop at a genuine choice
   with `self.predict()`. Reveal the result through visible state. Explain why it
   happened and where the explanation stops applying. Run the critique in
   `references/teaching.md` and revise weak beats before rendering.
   Pair each line with the state before and after it, the action that changes it,
   and the cue word. Use `references/recipes.md` for layouts. Keep actors in place
   across replays. Let the viewer see the evidence before narrating the conclusion.
3. **Write the scene** in the user's working folder (not inside the skill), e.g.
   `./scenes/consistent_hashing.py`:
   ```python
   from manim import *
   from sdanim import *

   class ConsistentHashing(SystemDesignScene):
       def construct(self):
           self.show_title("Consistent hashing")
           ...
   ```
4. **Render a draft and look at it.** Never trust the exit code alone.
   ```bash
   SK=~/.claude/skills/sysdesign-anim
   $SK/.venv/Scripts/manim -ql -s scenes/x.py MyScene     # last frame PNG only (fast)
   $SK/.venv/Scripts/manim -ql scenes/x.py MyScene        # 480p15 mp4 draft
   SDANIM_TTS=silent $SK/.venv/Scripts/manim -ql ...      # narrated scene, no network/audio
   ```
   (macOS/Linux: `.venv/bin/manim`.) To inspect the middle of a video, grab frames:
   `ffmpeg -ss 7.5 -i media/videos/x/480p15/MyScene.mp4 -frames:v 1 f.png`, then Read the PNG.
   Check: nothing overlaps, labels readable, nothing off-frame, arrows don't cross cards,
   the packet visibly travels the right way. Watch the crucial sequence muted.
   Can you infer what changed and why? Check that the question holds before the
   reveal, totals match the trace, and the spoken explanation leaves time to look.
5. **Final render:** `-qh` (1080p60) or `-qk` (4K). Add `--format=gif` for a GIF.
   Output lands in `./media/videos/<file>/<quality>/`.

## Narration (voiceover)

Videos are **narrated by default** when the user wants an explainer: subclass `NarratedScene`
instead of `SystemDesignScene` and wrap each beat in `with self.say("..."):`. Skip narration
only if the user asks for a silent video or GIF.

```python
class Sharding(NarratedScene):
    def construct(self):
        with self.say("One database can only hold so much. <bookmark mark='split'/>So we split it.") as t:
            self.show_title("Sharding")
            self.play(draw_in(db))
            self.wait_until_bookmark("split")     # starts exactly on the word "So"
            self.play(...)
        with self.say("Each request is routed by its key.") as t:
            self.play(stream(conn, n=4), run_time=t.duration)   # fill the sentence
```

- Write narration like a teacher talking (rules in `references/teaching.md`): "you / your app",
  short sentences, one idea per `say`, 8–25 words, every term defined before it's used,
  the recap only uses words the video taught. Captions are the term or the rule, never
  the narration read back.
- Animations inside the block play while it's spoken; the block waits for the speech to end.
  Use `t.duration` to stretch motion over the line, and bookmarks to land motion on a word.
- Voice engine: `SDANIM_TTS` env var or the scene's `tts` attribute:
  `edge` (default, natural Microsoft neural voice, needs internet, exact bookmarks),
  `gtts`, `pyttsx3` (offline), `silent` (no audio, read-time durations: fast drafts).
  Default voice `en-US-BrianMultilingualNeural` at `rate = "+0%"` (chosen for clarity; faster
  rates blur consonants). Change with class attr `voice = "en-US-AvaMultilingualNeural"`
  (list: `.venv/Scripts/edge-tts --list-voices`).
- Pronunciation is fixed automatically (`sdanim/pronounce.py`): ALL-CAPS acronyms are spelled
  letter by letter (API -> "A P I", QR -> "Q R", APIs -> "A P I's"), except words in
  `SAY_AS_WORD` (REST, JSON, CRUD, CAP, ...). Tech names (k8s, nginx, kubectl, OAuth, NoSQL, p99)
  and units after numbers (50ms, 16GB) are expanded. Subtitles keep the original text, so
  write narration normally. For a new mispronounced word, add it per scene with
  `pronounce = {"Kafka": "Kaf-ka"}` or to `PRONOUNCE` in `pronounce.py`.
- Edge audio gets an ffmpeg clarity pass (rumble cut, +3 dB presence, -16 LUFS loudness);
  `clean_audio = False` turns it off.
- Audio is cached in `media/voiceovers/`; re-renders don't re-synthesize unchanged lines.
- The narration text is sent to Microsoft's (edge) or Google's (gtts) TTS service.
  Use `pyttsx3` or `silent` if that's not OK.

## Hard rules

- **No LaTeX.** Never use `Tex`, `MathTex`, `Matrix` or `Code` with LaTeX: it is usually not installed.
  Use `script()`, `label()`, `heading()`, `mono()` (all Pango `Text`). For a formula write
  plain Unicode: `mono("hash(key) % N")`.
- **Subclass `SystemDesignScene`**, not `Scene`: it sets the background and gives you
  `show_title`, `caption`, `quote`, `step`, `pros_cons`, `panel`, `people`, `wipe`.
- **Build from library icons** (`Node("database", "Orders DB")`). If a component is missing,
  compose one from primitives in the same style (thin `STROKE` outline, one palette hue,
  no fills except small accents), not downloaded SVGs or images.
- **One hue per component family** (see style guide). Request = AMBER packet, success = GREEN,
  failure = RED. Keep the meaning of a colour fixed for the whole video.
- **Style, not brand.** This imitates a visual language. Don't put another company's name,
  logo, mascot or intro on screen.
- Keep everything inside the frame: x ∈ [-6.6, 6.6], y ∈ [-3.6, 2.9] under a heading.
  Use `tiers(...)`/`fit(...)` for automatic scaling.
- `wipe(keep=[...])` between beats. Don't let the screen accumulate clutter.

## Fonts

Headings use a marker-style handwriting face, captions a looser script. `sdanim.theme`
uses **Permanent Marker** (heads/labels) and **Caveat** (script), bundled in `sdanim/fonts/`
(Google Fonts; Apache-2.0 / OFL) and registered automatically. If they are missing it falls back
to `Ink Free` / `Segoe Print`. Permanent Marker has no Greek or most symbols: put λ, →, ≈, etc.
in `mono()` text, not `heading()`/`label()`.

## Setup on a new machine

```bash
cd ~/.claude/skills/sysdesign-anim
uv venv --python 3.12 .venv
uv pip install --python .venv/Scripts/python.exe -e ".[voice]"     # manim + narration
```
Requires ffmpeg on PATH. Python 3.12 is used because manim's binary deps
(pycairo, manimpango) have wheels for it on Windows.
