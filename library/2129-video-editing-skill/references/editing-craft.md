# Editing craft

The engine executes; these are the judgement calls that make an edit good.

## Structure
- **Hook in the first 1-2 seconds.** Open on the most surprising, specific or emotional line, even if
  it was said later (move it to the front). Pattern: bold claim / question / result first, then "here's how".
  Pair it with a title_card or kinetic_text and a punch-in.
- **One idea per beat.** Cut tangents that don't serve the promise of the hook.
- **End clean:** last line lands, then CTA (subscribe_cta / handle) or loop back to the hook for shorts.
- Long-form: chapters every 2-4 minutes (chapter_title), re-hook after each section, b-roll every 5-15 s.

## Choosing takes
- `⟲ redone in P#` means the speaker restarted: keep the later, complete take unless the earlier one
  has more energy and is complete.
- Prefer takes with steady pace, no stumbles, eyes on lens, strong ending intonation.
- Use `vedit view` to compare candidates when the transcript can't tell (energy, face, gestures).

## Pacing
- Remove dead air: gaps over the style's `max_pause` (0.12 s hormozi … 0.6 s cinematic).
- Remove hard fillers (`~um~`) always; soft fillers (`°so`, `°like`, `°মানে`) only when they weaken the line.
- Keep breaths that carry emotion; don't machine-gun every gap in calm styles.
- **J/L cuts** (audio leads/trails video) for interviews and b-roll so cuts feel natural: put b-roll
  0.2-0.4 s before the word it illustrates. On talking heads set `audio_lead` (0.30 s, the produced and
  selfie grammars do it on every real cut): `references/grammars.md`.
- **Grammars** set framings, settles, punch-ins, black-and-white beats and pace as measured numbers for
  produced, selfie, showcase, tutorial and faceless videos: `vedit grammar apply` (`references/grammars.md`).
- Punch-ins (zoom 1.0→1.08-1.15) hide jump cuts; alternate levels between consecutive cuts of the
  same shot. Never zoom so far that the face is cropped.

## Transitions with a cause

Use 3-5 kinds in a video, each caused by something on screen. At most a third of the seams between beats are
hard cuts, and two worlds never crossfade into each other. The numbers below are HyperFrames' measurements of its
official films.

| Transition | How it is built | In vedit |
|---|---|---|
| Dip cut | the outgoing shot darkens about 40% for 3 frames, then a hard cut, so the cut reads as meant | `dip`, 0.1 s |
| Blur swap on one stage | out: about 8 px of blur in 0.13-0.2 s; in: sharpens in 0.13 s; the ground never cuts | `blur_swap`, 0.2-0.25 s |
| Iris from the click | a circle opens from the clicked point onto the next world, in 0.15 s | `iris@x,y` (0..1 of the frame), 0.15-0.4 s; `iris` opens from the centre |
| Whip | a horizontal or vertical smear of 0.13-0.3 s; the arriving element lands blurred and sharpens | `whip`, `whip_up`, ... 0.13-0.3 s |
| Zoom through | the camera tracks in with blur, then scales through (strong ease-in, 0.35 s) into the next frame | `zoom_through`, 0.35-0.5 s |
| Object becomes the world | a card grows past the frame in 0.65 s (ease-in-out, its radius shrinking); the rest blurs about 15 px and fades in 0.3 s | a composition or an effect (`fx_layer_explode`, `fx_letter_dive`) |
| Morph | one container widens into the next (110 to 880 px in 0.2 s, `power3.out`) with a horizontal blur 12 to 0 | a composition |
| Carry across | the result shrinks 1 to 0.6, blur peaking at 6 px mid-move, and lands inside the next scene | a composition; QA's `carry` score checks it |
| Colour flood | the hero stays while the whole ground changes colour in about 0.4 s, `power2.inOut` | a composition; `fx_letter_dive` floods |

## Footage looks

Eight looks for footage edits are presets in `presets/aesthetics/look_*.json`, after lemo-opuscar's Edit &
Documentary cards. Each sets a grade, captions, pacing, music, sound, its graphics and transitions:

| Look | Grade | Graphics |
|---|---|---|
| `look_caption_news` | clean | big boxed captions, `look_ticker` |
| `look_newsreel` | `newsreel` (black and white, grain, flicker) | `look_intertitle` |
| `look_countdown` | punchy | `countdown`, `progress_bar` |
| `look_city_symphony` | golden | chapter times; cuts on the beat |
| `look_visual_investigation` | `investigation` | `look_evidence`, `card_source_screenshot` |
| `look_kino_montage` | `kino` (hard black and white) | `look_kino_type` (red diagonals) |
| `look_telestrator` | `broadcast` | `look_telestrator` (marker over a freeze) |
| `look_news_package` | `broadcast` | `look_ticker`, `lower_third` |

Apply one with `vedit style apply look_newsreel --project <p>`: it sets the grade and the caption style and returns the rest as direction (pacing, music, sound, graphics, transitions). Channels and papers in them are made up; never imitate a
real broadcaster's identity.

## B-roll
- Literal first (show the noun), then emotional. 1-3 s each in shorts, longer in cinematic edits.
- Cover jump cuts and long explanations; never cover the hook's face moment or punchlines.
- Match the grade. B-roll is muted; if its natural sound adds to the moment, add that sound as a quiet
  `ambience` audio clip so the voice always stays on top.
- **Collage B-roll** turns an abstract line into one sharp image: black-and-white halftone cut-outs and a
  coloured paper card or two on a flat ground, assembling from empty. Three gates, each waiting for the owner:
  1. `vedit collage brief <p> <id> --line "..."`: write the metaphor (meaning, emotion, proposition, 3-6 objects,
     ground, accent, order), then `vedit collage approve <p> <id> --gate metaphor`;
  2. `vedit collage still <p> <id>`: the still; approve it with `--gate still`;
  3. `vedit collage animate <p> <id>`: the assembly, as an overlay.

  The web-AI route for gate 3 is the owner's Gemini in their browser, from the first and last frame, asked per
  use.
- **Remake**: `vedit remake plan <ref.mp4> <p>` measures a reference's shots (lengths, motion, loudness, the
  loudest moment) into `remake/plan.md` with a numbered shot sheet. Fill what each shot does and what of the
  owner's fills it, build, then `vedit remake compare <ref> <p>` shows the reference and ours at the same relative
  moments. Take the structure and the timing, never the content: no faces, logos, footage, music or words of the
  reference.

## Captions
- Position: vertical video 38-45% from the bottom edge is clear of TikTok/Reels UI (y ≈ -0.36…-0.45).
  Never under the face; move per chunk (`y`) when the subject is low in frame.
- 1-3 words for shorts, sentence mode for podcasts/long-form. Emphasise the money words.
- Bangla: no uppercase transform; keep spoken English words in English (Banglish).

## Motion graphics
- Every graphic must earn its place: emphasise, explain, or brand. Too many = noise (users often delete
  extras in CapCut; the learned profile will tell you).
- Enter on the word, exit before the next idea. Typical 1.5-4 s.
- Respect the safe zones: keep text out of the top 10% and bottom 20% of vertical frames and away from
  the right edge (platform buttons).

## Sound
- SFX on motion: whoosh on fast transitions/wipes, pop on emoji/text pops, click on UI, impact on
  text_punch, riser into reveals. Keep them 6-12 dB under the voice.
- Music: choose by style mood; duck under speech (automatic); swell in gaps and the outro.
- Final loudness: -14 LUFS for YouTube/TikTok/Reels/Shorts (engine default), true peak ≤ -1.5 dBTP.

## Platform specs
| Platform | Ratio | Length sweet spot | Notes |
|---|---|---|---|
| TikTok | 9:16 1080×1920 | 15-60 s | bottom ~20% and right edge covered by UI |
| Reels | 9:16 | 7-30 s (up to 3 min) | same safe zones; cover frame matters |
| Shorts | 9:16 | up to 3 min | loopable endings do well |
| YouTube | 16:9 1920×1080 or 4K | any | chapters, end screen last 20 s |
| Feed (IG/LinkedIn/FB) | 4:5 or 1:1 | 30-90 s | captions essential (muted autoplay) |

## Self-review checklist (before presenting)
Hook lands in 2 s · no stumbles left · no flash frames or black gaps · captions readable and correct ·
graphics on-beat and inside safe zones · music never fights the voice · ending clean · QA has no errors.
