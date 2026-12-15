# Directing

The method behind every film. Pair it with [story-and-treatment.md](../story/story-and-treatment.md) (what to write before
drawing) and [code-animation-engine.md](../animation/code-animation-engine.md) (how to build).

## 1. Take the brief (once)

Ask once, in a single message, then no more questions until the stills. Defaults for everything not asked:

| Setting | Default |
|---|---|
| Length | 30-60 s. Beyond 2-3 minutes cost multiplies: say so |
| Frame | 1920x1080, 24 fps (vertical: `--size 1080x1920` on every render tool, lay out from `innerWidth`/`innerHeight`) |
| Voice + subtitles | in the language the user writes in; subtitles burned in and exported as `.srt` |
| Loudness | -14 LUFS integrated, true peak about -1.2 dB |
| Look | proposed by you in the stills step; the user approves it there |

Plan changes, not questions: no voice / no subtitles (drop the steps, note it in the treatment); the user's own
recording (use it as is, transcribe with faster-whisper for word timings); their logos, photos, footage (only if they
have the rights; otherwise draw fictional stand-ins).

## 2. Find a benchmark first

Pick one or two reference works (films, title sequences, ads, explainers) that set the bar for this topic. Write
down **what to learn** (composition, pacing, camera grammar, colour logic, score shape) and **what not to take**
(characters, designs, melodies, specific shots, logos, fonts). The benchmark lifts quality more than any rule here.

## 3. Prove the look (stills gate)

- **With characters:** model sheet (turnaround, 3-4 expressions, 2-3 key poses, palette) + two style frames.
- **Without characters:** three style frames from the film, one of them the signature shot.
- Render them with the real drawing code (`render/still.mjs`), tile them with `render/sheet.py`, check them yourself,
  then send them and **wait**. Fix what the user says on stills; it is ten times cheaper than on a render.
- An open direction (a new character interpretation, a new look) gets three options on the same frame.
- Dark scenes: keep the subject readable. "Night" means a dark wall with one warm source, not a dim, muddy frame.

## 4. Sound is half the film

- Every visible action has a sound, matched to its material (paper, wood, metal, cloth, glass).
- Three layers: ambience bed, foley tied to actions, music. Duck music under voice and key foley.
- At least two real silences (or near-silences) before the turn or the emotional peak; the first sound after the
  silence is one of the most important sounds in the film.
- Use sound as a transition at least twice: J-cut (next scene's sound arrives early) or L-cut (last scene's sound runs over).
- Avoid generic "piano and strings"; choose instruments that belong to the film's world.

## 5. Rhythm: the music grid comes first

- Write the cue map before animating; picture locks to the grid. Shot lengths are whole numbers of beats or eighths.
- Vary the pace: alternate fast and slow, one clear acceleration or deceleration, one breath (a long take or held pause).
  A film at one even speed has failed.
- Accelerate by shortening shots on a constant tempo (e.g. 6 -> 4 -> 3 -> 2 -> 1 eighths), then let the last beat
  breathe. Cuts, musical hits and sound effects all land on grid points.
- One action, one sound, one cut, but don't cut on every beat. Leave time to see.
- **Pace for the viewer, not the clock.** Subtitles >= 1.8 s and >= the spoken line + 0.6 s; text holds
  letters / 15 + 1.5 s (English) or characters / 4.5 + 1.5 s (Chinese) after it has animated in; title cards >= 4 s.
  Make it fast with fewer words per screen, not by cutting before people finish reading. When in doubt, slower.

## 6. Camera: every shot needs a reason

- At least four different camera moves and real changes of framing (wide / full / medium / close / insert).
  2D has a camera too: push, pull, pan, parallax, focus pulls, frames within frames.
- One signature shot people remember: a oner, a scale reveal, a transition made from the film's own material.
- One consistent transition grammar; avoid default fades and hard cuts as the only tools.
- At key moments the subject fills at least a third of the frame height, with a readable silhouette.
- Any effect that follows a subject (iris, spotlight, zoom target) goes through one world-to-screen function (`CAM.toScreen`).

### Shot rules that keep it readable

- **One focal action and one big silhouette per shot.** Shots are 1.4-4 s, so the gag must read instantly.
- **The lead fills about 40% of the frame height** in most shots, not just at key moments.
- **Rank the motion with numbers:** each shot has exactly one hero move, and everything else holds, waits or drops
  to roughly 40% opacity. Supporting moves cover about half to two thirds of the hero's distance and begin 0.1-0.2 s
  after it; background loops move less than a twentieth as far as the hero. When elements arrive in sequence, launch
  each one once its predecessor is a third to half of the way through (values: [code-animation-engine §5](../animation/code-animation-engine.md)).
- **Every shot has a camera move** (drift, push, pan, a fast push into a hit). A locked-off shot needs a reason.
- **Motivated transitions:** an action carries across the cut (a throw lands in the next shot, a zoom continues),
  and section breaks get a covering wipe (brush, ink, a prop) that hides the swap.
- **Open and close on the same image**, changed by what happened in between.
- **Text-light:** big sound words and the one key number; no small labels on objects.

### Default-look ban list (per film)

Generated motion drifts to the same stock look. Start each film's `BANNED:` row (TREATMENT.md §4) from this list:
glow and bloom · lens flares · decorative particles · everything fading in at once · fade-and-slide-up on every
element · everything centred · text that moves while it is being read.

- **Per film, not global.** A look the user asked for or approved overrides it (for example navy science
  backgrounds, or glow that is part of the subject, like a lit window).
- **After each first render** (stills or first cut), write down which defaults slipped in anyway, by name, and add
  them to that film's `BANNED:` row. Re-check the next round against the row.

## 7. Performance

- Anticipation, action, follow-through on every meaningful move. Characters change emotion; they don't just slide.
- Blend poses with keyframes and easing; never switch poses inside an `if` (except a deliberate one-frame comic pop).
- Held props sit between the palms; a rolling object turns by distance / radius.
- Step through key actions at 0.2 s intervals, enlarged. Check every expression at final size (eyebrow direction:
  "worried" and "angry" are one flip apart).

## 8. The failures seen most

Subject too small or pushed to the edge · too dark to read, or a colour on the same colour · subtitles covering the
subject · a gag too fast to understand · motion too fast to read · blank frames inside transitions · an effect that
stops tracking its subject after the camera moves · shots that are a still picture with a transition on each end ·
character lines breaking at joints.

## 9. Copyright red lines

References teach grammar only. No existing works, brands, characters or events appear unless the user owns them or
has the right to use them. Only CC0, CC BY or OFL assets, each listed in `CREDITS`.
