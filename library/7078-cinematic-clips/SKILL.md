---
name: cinematic-clips
description: >-
  Write a Google Flow storyboard of cinematic multi-shot 10-second clips for
  any genre starring the Yetis (Papa Yeti, Mama Yeti, Babu Yeti): slapstick,
  magic and fantasy, mystery, fights and action, adventure, heartfelt drama,
  in 3D animation or another look, with the Yetis' own magical powers and
  superpowers (light from their hands and eyes, frost breath, snow and wind
  shaping, mending, super strength, speed, and giant leaps), each Yeti with
  its own colour, sound, and power arc. A single clip, a chain, or a
  multi-minute episode. Every source (a draft, a reference video, a pasted storyboard) is
  rewritten as a new original story with a new cast, places, and events.
  Uses the project's Flow workflow: @ Character names in each Cast line for
  the Flow Character Linker, the three Agent instruction cards, plates, Image
  map, end frames, and headings the Flow Storyboard Downloader, Flow Account
  Seeder, /create-flow-assets, /flow-characters, and /flow-agent-setup read.
  Beats are written in a compact slapstick form or a full shot-grammar form
  with an Audio line. Free of the project's look and content rules (character
  locks in prompts, avoid line, style lock, magic and effect limits, wardrobe,
  fixed beat clock, 3x2 grids, no-dialogue rule). Use for "cinematic clips",
  "clip prompts", "slapstick", "magic scene", "Yeti powers", "superpowers",
  "magical Yetis", "fight scene", "action
  sequence", "mystery", "an episode like the coyote one", "prompts like the
  hanfu story", or /cinematic-clips.
---

# Cinematic clips

Writes a Flow storyboard for any kind of story: N clips of 10 seconds, each a
multi-shot sequence with hard cuts, readable action, and synced sound. The
Yetis are always the heroes, and in any film with magic or action they have
powers of their own (section 7). The story is always new.

Read before writing:

- [references/flow-workflow.md](references/flow-workflow.md): the file layout,
  the Agent prompt lines, the three cards, and the tools that read them. Follow
  it exactly; the tools break on other headings.
- The reference storyboard for the format you pick (section 3), for pacing and
  beat style only. Never reuse their casts, places, gags, or plots:
  - [references/reference-slapstick.md](references/reference-slapstick.md):
    35 clips, 5:46, a desert chase in the compact form.
  - [references/reference-fantasy.md](references/reference-fantasy.md):
    4 clips, kindness, a magical rescue, a mystery watcher, a mud-pit
    comeuppance, in the full form.
- `prompts/babu-yeti-garden-of-voices-470s-16x9-storyboard.md`: a finished
  project storyboard, for the wrapper (cards, setup prompt, Image map,
  `Images:` lines, `Cast:` lines) and, when there is speech, its `Voices:`,
  `Speech:`, `## Voice cast`, and `## Script`.

## 0. What applies and what does not

**Used, from the project's Flow workflow:** saved Characters called by
`@Name` once per Agent prompt in its `Cast:` line; story cast Character files
in `prompts/characters/`; the three Agent instruction cards; plates named
`Plate - <Location>`; the Image map and `Images:` lines; end frames
(`End frame V<N>`); the 3 Character / 7 reference limit; the
`# <Title> <N×10>s Storyboard` and `## Video N - <Title>` headings; and, when
anyone speaks, the `Voices:` / `Speech:` lines, `## Voice cast`, and
`## Script` of `story-to-storyboard` section 3.

**Not used**, even though some load automatically:
`.agents/rules/character-consistency.md`, `character-consistency-alt.md`,
`prompt-assembly.md`, `cinematic-direction.md`, and the content limits of
`google-flow.md`. So, in this skill's output:

- No Character Locks pasted into prompts, no style lock, no fixed avoid line,
  no expression table, no fixed six-beat clock, no `In frame:` requirement
  (except in speech films, section 3), no 3x2 grids, no cover stills unless
  asked, no `check_filter.mjs` gate.
- Magic in any form, and above all the Yetis' own: light from a Yeti's hands
  or eyes, frost breath, snow and wind shaping, mending, lifting, super
  strength, super speed, giant leaps (section 7), as well as magic from story
  cast (ribbons of light, levitation, spirit creatures, transformations of
  objects). Fights, chases, weapons and props, villains, peril, falls, mud,
  cartoon physics, smash cuts, whip pans, dust and smoke around a Yeti, high
  angles, dutch angles, and wide shots of Yetis in action are all allowed.
- A Yeti may carry, ride, wield, or be tangled in props, and wear a costume
  piece when the story needs one (the `Cast:` line says so for that video).
- Supporting cast may be humans, animals, or invented creatures, with tails,
  clothes, hats, and anything else.

Only practical limits remain: one 10-second generation per clip, the Flow
reference limits, every story rewritten (section 2), and violence at the level
of a family adventure film (section 6).

## 1. Inputs

Take from the request, and ask only for what is missing and not guessable:

1. **Source.** A premise, an outline, a draft story, a pasted storyboard, or a
   reference video. With only a genre or a mood, invent the story.
2. **Scope.** One clip, a chain, or a target runtime (`ceil(seconds / 10)`
   clips; a source window shorter than 10 seconds is "paced to 10s").
3. **Genre and tone.** Slapstick, magic, mystery, fight, action, adventure,
   drama, or a mix (section 6).
4. **Look.** Default 3D animated. Another look only when asked (live-action
   35mm with the Yetis as stylized 3D characters in it, stop-motion,
   painterly), never named after a studio or film.
5. **Orientation.** Use the one the request or an existing storyboard names;
   otherwise ask once: "Which aspect ratio should this film be: vertical 9:16
   (Reels, Shorts, TikTok) or horizontal 16:9 (YouTube, widescreen)?"
6. **Speech.** Default wordless (music, effects, gasps, laughs). Dialogue or
   narration only when asked.
7. **Yeti powers.** In any magic, fantasy, action, or adventure film, at least
   one Yeti has a power and uses it on screen (section 7), unless the user asks
   for a film without them. Take the powers from the request; otherwise pick
   them from the kits in section 7 by each Yeti's role in the story.

A reference video is watched, never guessed: extract a contact sheet with
`ffmpeg -i <video> -vf "fps=1.5,scale=480:-1,tile=4x4" -frames:v 1 sheet.png`
(one per 10 seconds with `-ss` for longer videos) and note its pacing, shot
sizes, and cut points only.

## 2. Always a new story

The project never adapts a story as it is. Every source, whether the user's
own draft, a reference video, a pasted storyboard (like the two references),
a folk tale, or a film the user describes, is used only for its **shape**:
genre, pace, how tension rises, and the kind of ending. Everything the viewer
sees and hears is rewritten:

1. **New cast, different kinds.** Every source character is replaced by a new
   character of a different kind: a different species for an animal, a
   different trade, age, or kind for a human, a newly invented design for a
   creature. None of the source's species, character types, or names appear
   anywhere in the film, not even as extras (a coyote chase has no coyote, no
   ostrich, no roadrunner; a hanfu story has no peasant girl in braids, no
   silk-robed rival, no white spirit in a sash). Each new design gets its own
   colours and one unique detail.
2. **The Yetis are the heroes.** The hero role goes to a Yeti by role: small,
   young, curious, kind is Babu Yeti; strong, steady, protective is Papa Yeti;
   caring, wise, patient is Mama Yeti. A Yeti is in every video and owns the
   main emotional turn. A Yeti never plays the villain, the fool, or the loser;
   the trickster or bully is story cast and takes the fall.
3. **New places.** Move the story to a new world (Himalayan forests,
   villages, snowfields, rope bridges, monasteries, terraced farms, ice caves,
   a monsoon market, or anywhere the story wants), never the source's.
4. **New events.** Keep the *job* of each key event (a fall that needs a
   rescue, a trick that backfires, a watcher who becomes a friend) but invent
   the event itself. For each beat that still resembles the source, change at
   least two of setting, prop, action, and framing (a collapsing plank bridge
   over a canal becomes snapping ice over a glacier stream; a mud pit becomes
   a hidden snowdrift; popcorn spectators become two marmots sharing roasted
   corn).
5. **New title, names, and lines.** A new title led by the Yeti who carries the
   story; new Character names; every spoken line written fresh.
6. **No famous signatures.** No franchise, studio, film, character, director,
   song, or "in the style of". No signature gadgets or gags of a famous cartoon
   (rocket skates, mail-order crates, anvils, painted tunnels, a falling
   piano). Named cultures, crafts, and places are fine.

Write the cast map and the changes into the storyboard's `## Story rewrite`
section, and save the rewritten story as prose to `stories/<slug>-story.md`
(`# <Title>`, an italic line linking the storyboard, `## Cast`, `## Story`
covering every video in order, `## Moral` if it has one). The source's names
appear only in the `## Story rewrite` table's first column, never in the story
file or any prompt.

## 3. Pick the beat format

The wrapper (references/flow-workflow.md) is the same for all three; only the
beat lines differ.

| | **A. Compact** | **B. Full shot grammar** | **S. Speech** |
| --- | --- | --- | --- |
| Best for | Long episodes, chases, slapstick, many clips | Story films, magic, mystery, drama, fights with feeling | Any film with dialogue or narration |
| Beat syntax | `0–1s: ...` | `[0–2s] ...` (decimals allowed: `[4–6.5s]`) | `00:00-00:02.5, <framing>, <angle>. In frame: <names>, and no one else. ...` |
| Extra line | `Look and sound:` (the shared continuity paragraph) | none | `Voices:` and `Speech:` |
| Beats per clip | 1 to 6 | 3 to 5 | 3 to 6 shots, each at least 1.5 s |

Speech films use form S so `node .agents/skills/story-to-storyboard/check_speech.mjs <file>`
can check the timing. Follow `story-to-storyboard` section 3 for the lines,
windows (00:00.5 to 00:09.5, about 2.8 words a second, about 22 words a clip),
voices (Papa Yeti `Iapetus`, Mama Yeti `Erinome`, Babu Yeti `Puck`), and the
`## Voice cast` and `## Script` tables.

### Format A: compact

The **`Look and sound:` line**, written once and repeated word for word in
every Agent prompt:

`Use a <widescreen 16:9> picture with <3 to 5 concrete ground, sky, key light, fill words> and grounded contact shadows. Preserve the stylized <fur, feathers, cloth>, elastic expressions and <physical comedy / action>. Give each gag a readable setup, action and reaction. Use clean cuts between the specified beats. Keep the action within the frame. No dialogue, captions, logos or generated text. Use only light <setting> ambience and synchronized action sounds where specified.`

**Beats:** 1 to 6 lines covering 0 to 10 with no gaps. Each beat: the shot
(`Cut ...`, `Hard cut ...`, `Return ...` from beat 2, with size and angle),
the placement (left, right, foreground), one action and its counter-action,
the camera's job (track alongside, tilt up after, hold). Sound only in the
last beat, as `Use <2 or 3 plain physical sounds>.` The `Audio:` line then
just says `Light <setting> ambience and the synchronized action sounds the beats name. No dialogue, no lyrics.`

### Format B: full shot grammar

**Beats:** 3 to 5 paragraphs, `[start–end s]`, covering 0 to 10 exactly.
Each, in order:

1. Transition from beat 2: `Hard cut to`, `Smash cut to` (a sudden fall or
   break), `Match cut following <a motion or shape> into`.
2. Shot size, angle, camera move (`Medium long shot, low angle, vertical
   pedestal down with a swift tilt down`; `Over-the-shoulder close-up, eye
   level, static camera with a smooth rack focus`).
3. Setting in one clause of concrete things.
4. Composition and continuity: rule-of-thirds positions, `maintaining a strict
   180-degree axis`, `keeping screen direction consistent`, entering from a
   named side, moving right-to-left.
5. Action and face: one clear action per character, the expression and how it
   changes (`her tense frown slowly melts into a shy smile`). Linked
   Characters by plain name only (their saved Character carries the look);
   unlinked ones with a short inline descriptor each time.
6. Lighting and lens: key, quality, direction, motivated sources (a glow from
   hands, an eye), palette, depth of field, motion blur.

A beat may hold two short shots joined by a cut. The **`Audio:` line** lists,
in beat order: the score (mood, instruments, tempo), effects synced to
actions, wordless voices (a gasp, a sob, a scream, a relieved exhale, an
animal call), and a closing sound, then `No dialogue, no lyrics.`

## 4. The Yetis and the cast

- **Linked:** each Yeti in a video is linked (`@Papa Yeti`, `@Mama Yeti`,
  `@Babu Yeti`) and listed first in the `Cast:` line. Its saved Character
  carries its look, so a prompt never describes a Yeti's colour, tuft, face,
  or build, only what it does, what it feels, and anything it holds or wears in
  this story. The one thing to write is scale, in every video where Babu Yeti
  shares a shot with a grown-up: `Babu Yeti is about half a grown-up's height; the top of his curl reaches a grown-up's belly.`
- **Story cast:** each named supporting character is a Character too,
  `@<Name>`, two or three words naming who it is (`@Zorba Sand Cat`,
  `@Lhamo Weaver`), spelled identically everywhere. Reuse a file in
  `prompts/characters/` when one fits and is not a kind from the source;
  otherwise `/flow-character-builder <storyboard>` writes it. The `Cast:`
  line adds its size (`Zorba Sand Cat is about the size of a house cat.`).
- **Unlinked:** at most 3 Characters per video, so groups and extras beyond
  that (a flock, two spectators, a crowd) are written in the `Cast:` line as
  `Not linked, drawn only from these words: <full description>`, the same
  words in every video. Never unlink a Yeti to make room.
- **What heroes do:** they may use their own powers (section 7), fight,
  chase, fall, get muddy, cry, and win, by courage, kindness, timing,
  cleverness, or a power used at the right moment. Story cast may have magic
  too (a spirit who rescues, a mentor who teaches), but the decisive use of
  power in the climax belongs to a Yeti. Give them the calm,
  decisive role (planting their feet, sheltering someone smaller, one perfect
  move) and let comic beats land on them only lightly (a double take, fur
  puffing up, a sneeze that blows a rival away).
- In a live-action look, the Yetis stay stylized 3D characters composited into
  the live-action world unless the user asks otherwise.

## 5. Clips that connect

- **Handoffs.** Each video after the first opens on `End frame V<N-1>` and its
  first beat continues it: `Continue ...`, `Finish ...`, or `Hold ...`, with
  the same positions, travel direction, light, and mid-action state. The
  `Images:` line describes what that end frame shows. A **scene break** (new
  place or time) opens on that location's plate instead, after a clip that
  ended on a clean hold or a dip toward black.
- **End states.** End every clip on something the next can use: `End as ...`,
  `End mid-...`, `End on <a face>`, a cliffhanger insert (an eye igniting), a
  dip toward black, a closing image.
- **Same words for the same things.** The look line, the `Setting:` sentence
  per location, `Look and sound:`, and every unlinked description repeat word
  for word, so the clips match.
- **Cutaways to watchers** keep several threads alive (spectators reacting, a
  rival watching off-screen with an intrigued frown).
- **Callbacks and running gags:** an object or creature from early on returns
  with new meaning; spectators whose snack keeps changing.
- **Short last clip:** if the runtime leaves less than 10 seconds, write the
  action to that time, then hold the composition to 10 seconds ("No characters
  re-enter") and note in the format paragraph that the hold is trimmed in the
  edit.
- **Presentation overlays** (a 9:16 black canvas around a 16:9 film, an
  "Episode 1" title) are an editing note in the format paragraph, never in a
  prompt.

## 6. Genre playbook

Mix freely; most good clips use two.

- **Slapstick.** Setup in 1 to 2 seconds with the threat hidden; one long
  action beat; payoff in short cuts from new angles; a held reaction. Describe
  the gag by shape and reveal it later ("a rounded mass of fur tumbles out").
  Pain becomes shape: folds, recoils with exaggerated elasticity, eyes spin.
  Comic stings in plain words (a downward woodwind sting with a wet squelch).
- **Magic and fantasy.** Source and effect in separate shots joined by a
  match cut: the caster concentrates, snaps eyes open, thrusts hands; the glow
  arrives elsewhere and does one physical thing (stops a fall, lifts someone to
  safety). Light it as a motivated source (`warm golden glow radiating from
  her hands`, golden bounce on the water). One colour and one sound per
  caster, all film long, and no two casters share a colour. The Yetis' own
  powers follow section 7.
- **Mystery.** Partial reveals: an extreme close-up through foreground leaves,
  an eye that ignites, a figure motionless half hidden in branches, seen past
  blurred foreground silhouettes. A watcher staring off-screen. A creature
  that looks into the lens, tilts its head, and leaves. Plant a visual link
  (matching colours or markings) and pay it off later.
- **Fights and action.** Keep the geography: a strict 180-degree axis, named
  screen direction, who is left and right. One exchange per beat (a lunge and
  a dodge, a swing and a block), each with an impact sound. Wide for geography,
  close for impact, inserts for hands, feet, and props. Smash cut on a break or
  a fall. Results show as dust, mud, torn cloth, stumbles, never blood or
  wounds. Villains lose by being outwitted, tripped, tangled, or dropped into
  mud, snow, or water.
- **Chase and adventure.** A new place with one obstacle per clip, tracking
  shots alongside or backward, ground-level feet and shadows, a whip pan to
  change place, an overhead to show the route.
- **Heart and drama.** Over-the-shoulder close-up with a rack focus to the
  face, a single tear, an expression that changes inside the beat, an embrace
  in soft wrap light, an insert of helping hands, a closing image backlit by
  the sun. Score: tender strings, piano, or flute.

**Episode shape** (for a minute or more; outline the clip titles first):
an opening incident that backfires on the rival; spectators or a watcher who
recur; escalation with bigger plans and a bigger payoff image; a chase or
journey through distinct places, one obstacle each; a slow interlude or
stand-off; a build or a reveal late on; a final set piece with everyone in one
tracking shot; a held closing image.

**Shot grammar to draw on:** extreme long, long full, medium long, medium,
medium close-up, close-up, extreme close-up, insert, two-shot,
over-the-shoulder, tableau; eye level, low angle, from underneath, ground or
paw level, high and wide, true overhead, frontal, profile, from behind;
static, tracking alongside or backward, pedestal, tilt, pan, whip pan, push
in, pull back, handheld, rack focus; hard cut, smash cut, match cut, cut from
black, dip toward black; overcast diffused, hard sun with cool sky fill,
golden-hour backlight and rim, wrap light, high-contrast silhouettes,
motivated glow, halation.

## 7. Yeti powers

The Yetis are magical. Each film gives them powers that fit the story, shows
them as clearly as any action beat, and lets them grow across the film.

### Power kits

Defaults by role; a story may pick others, and a Yeti may have one magical
power and one physical superpower. Each Yeti's colour and sound stay the same
all film, and differ from each other and from any story cast magic.

| Yeti | Magical powers | Superpowers | Default colour and sound |
| --- | --- | --- | --- |
| Papa Yeti | Shaping stone and ice: raising a ledge, sealing a crack, freezing a stream into a crossing | Super strength (holding up a collapsing wall, lifting a boulder, catching a falling cart), a planted stance nothing moves, a gorge-clearing leap | Ember-orange light; a deep warm thrum like a struck singing bowl |
| Mama Yeti | Mending and warming: cracked things made whole, frost melted, a wilted plant revived, a frightened animal calmed, a breath of warm wind | Swift sure-footed speed across snow, an unbreakable gentle grip | Honey-gold light; a soft rising hum with a bell shimmer |
| Babu Yeti | Playing with snow and wind: lifting snow into a spiral, shaping a snowflake bridge, puffing a gust, sparks that light a lantern | Bouncy super-leaps, a sneeze or puff that blows a rival over | Lilac sparkle; a tinkling chime |

Superpowers with no glow (strength, speed, leaps, a mighty breath) are shown
by physics, not light: feet sinking into snow, ice cracking under the soles,
a held strain before it gives, motion blur on the run with snow spray behind,
a slow-motion beat at the top of a leap.

### Shooting a power

Use the magic grammar of section 6 with a Yeti as the caster, in up to four
shots:

1. **The tell.** A Medium Close-Up or Close-Up of the Yeti's face: plants his
   feet, shuts his eyes, breathes in, snaps them open. Close enough for the
   Character to hold.
2. **The source.** Light gathers in the Yeti's five-fingered palms, held
   forward at chest height, or brightens in the irises, or frost streams from
   the mouth. Name the colour and say it falls on the fur as a rim (`lilac
   sparkle gathers in Babu Yeti's cupped five-fingered hands and rims his fur`).
3. **The effect.** A match cut following the light or the motion to the
   target, where it does one physical thing: snow lifts off a trapped friend,
   the cracked clay closes, the wall stops falling.
4. **The reaction.** The Yeti's face as it lands (surprise, effort, a grin,
   relief), or the one helped looking back at him.

A superpower beat is one shot that proves the feat: the threat, the Yeti, and
the one protected in the same picture, a moment where it nearly fails, then
it holds.

### Power arcs

- **Plant and pay off.** A power that matters in the climax shows first in a
  small or failed form: a few sparks fizzle in Babu Yeti's hand as he falls,
  and in the last video, used to help someone, they hold.
- **Why it works.** Powers answer the story's heart: they work when used to
  protect, rescue, mend, or forgive, and fizzle when used to show off or
  in anger.
- **Never to hurt.** A power stops, lifts, freezes in place for a moment,
  tangles, or drops a villain harmlessly into snow, mud, or water. It never
  strikes or injures anyone.
- **One power beat per clip** is usually enough; a climax clip may hold two.

### Keeping the Yeti on-model

A glowing Yeti is where a video model drifts, so:

- The light lives in the palms, the irises, the breath, and the effect, and
  falls on the fur only as rim and bounce light. The fur keeps its own
  colour: never glowing fur, a light aura around the whole body, a change of
  fur colour, a transformation, growth, armour, a costume of light, or
  markings. Eyes return to their own colour when the beat ends.
- Nothing above the head: hands cast forward at chest height, never raised
  overhead, and no glow, crown, or sparks above the tuft (it is where models
  add horns).
- Babu Yeti's height sentence still goes in every video he shares with a
  grown-up, power or not.
- Prompts never describe a Yeti's look while it casts: the saved Character
  carries it; the beat names only the light, where it is, and what it does.

### Flow's filter and powers

- Never a dome, ring, or wave of energy spreading from a Yeti's body across
  the land and reshaping it (the plot device of a famous animated Yeti film;
  the filter matches it even with nothing named), and never a power-up pose
  with energy swirling around the whole body.
- A power acts on one target in one place, and the prompt describes it by
  its material and light: snow, wind, frost, stone, clay, water, warm light,
  sparks.
- Never the words superpower, superhero, energy blast, force field, power up,
  or chosen one in a prompt. The skill and its cards may say "powers"; the
  beats say what happens.

## 8. When Flow refuses a clip

Ask Flow's Agent which words or images triggered it (Instruction 3 tells it to
answer). Then, one change at a time: remove any proper noun or famous-looking
beat and rewrite it by shape; soften the impact wording (a strike becomes a
shove into the snow); shorten the `Audio:` line; cut each beat to its main
action. For a refused Yeti power, in order: name the effect by its material
(`a burst of energy` becomes `lilac sparkle lifts the snow`); shrink it to one
target close to the Yeti; move the source from the eyes to the hands; drop
the light and keep the physical feat. Record the trigger and the fallback in
Instruction 2.

After generation, check each take: beats and cuts in order, screen direction
held, every Yeti on-model (fur its own colour while casting, nothing above the
tuft, eyes back to their colour after the beat), each caster's magic in its
one colour, and the end frame clean for the next clip. A take where the glow
recoloured the fur is regenerated. Regenerate rather than patch a clip whose key moment did
not land.

## 9. Output and checks

Save the storyboard to `prompts/<slug>-<N×10>s-storyboard.md`, with `-16x9-`
before `storyboard` for a horizontal film (`babu-yeti-glacier-spirit-40s-16x9-storyboard.md`),
and the story to `stories/<slug>-story.md`. Never overwrite either without
saying so. Write long films in batches of about 6 videos, in order.

Before handing off:

- [ ] `node .agents/skills/create-flow-assets/scripts/inventory.mjs <storyboard>` lists every plate, the film aspect, and every `@` name, with no problems.
- [ ] N `## Video` headings, N `Agent prompt:` blocks, N in Instruction 3, and N × 10 in the file name and title.
- [ ] Every `Cast:` line: at most 3 `@` names, each Yeti in the video linked and first, `@` used nowhere else in the prompt; every `Images:` line within 7 references.
- [ ] Every beat set covers 0 to 10 with no gap; every clip after the first continues its end frame or is a marked scene break.
- [ ] No source species, character type, name, place, or title appears anywhere outside the `## Story rewrite` table (`grep -i` each one).
- [ ] Powers: each caster's colour and sound are the same in every video and Instruction 2 lists them; every power beat has a visible source and one physical effect; no wave or dome from a Yeti's body, nothing above a tuft, and none of the words superpower, superhero, energy blast, force field, or power up in a prompt (`grep -i`).
- [ ] Speech films: `node .agents/skills/story-to-storyboard/check_speech.mjs <storyboard>` prints `OK`.

Hand off with the file links, N and the running time, the cast map in one
line, which story cast still need `/flow-character-builder`, and the next
steps from "Making the film" in references/flow-workflow.md. Writing prompts
never generates a clip; say so.

## 10. Example Agent prompts

Format B (story: Babu Yeti chases a runaway kid goat across a glacier stream;
`@Tsering Snow Pika` is a hidden spirit who saves him; `@Dawa Goatherd` is a
rival boy who watches):

```text
Generate Video 1 - Thin Ice as one 10-second Omni 1.2 Flash video, horizontal 16:9, 720p, exactly as written below. Generate it in Reference-to-Video (R2V, Ingredients) mode, never First Frame (I2V) mode: use the image Plate - Glacier Stream and every @ Character in the Cast line together as references, and make the first frame match the image Plate - Glacier Stream.
Horizontal 16:9 video, 720p, 10 seconds, five shots joined by cuts. Cinematic 3D animated Himalayan fantasy film, soft filmic lens, rich fur and snow detail.
Cast: @Babu Yeti, @Tsering Snow Pika, and @Dawa Goatherd. Babu Yeti, Tsering Snow Pika, and Dawa Goatherd exactly as their saved Characters. Tsering Snow Pika is about the size of a teacup. Not linked, drawn only from these words: one small black-and-white kid goat with stubby horn buds and a red wool tassel on its collar. Each shot shows only the characters it calls for, each exactly once. No other characters.
Setting: A glacier stream winding through a high valley of blue ice shelves and snow-dusted boulders, a frozen crossing of thin ice in the middle, prayer flags on a cairn at the left bank, and white peaks behind.
[0–3s] Long full shot, eye level, static camera across the frozen crossing. Babu Yeti runs right-to-left after the kid goat and scoops it up at mid-stream as the ice cracks in a spreading white star beneath him. Smash cut to a low angle from beneath the ice as plates tilt and Babu Yeti drops feet-first toward the dark rushing water, the goat clutched to his chest. Cool overcast light down the valley, high-contrast silhouettes, deep focus.
[3–5s] Hard cut to an extreme close-up through blurred frosted juniper twigs onto the round eye of Tsering Snow Pika on the upper third; its pupil ignites into a ring of glowing turquoise. Soft daylight with a motivated turquoise eye glow, ultra-shallow depth of field.
[5–8s] Match cut following turquoise ribbons streaming from Tsering Snow Pika's raised front paws into a low-angle long shot of the stream. The ribbons coil around the falling Babu Yeti, stop him above the water, and float him leftward onto the snowy bank by the cairn, the goat still in his arms. Natural backlight with strong turquoise bounce on the ice and snow, deep focus.
[8–10s] Hard cut to a medium close-up, eye level, static camera of Dawa Goatherd on a far boulder on the right third, staring off-screen left with a solemn, intrigued frown. End on his face. Soft diffused light, shallow depth of field.
Audio: Brooding low strings and quick crunching footsteps on ice, a sharp splitting crack and rushing water, a resonant chime, a sparkling magical charge and soaring strings, a relieved bleat from the goat, and a soft unresolved flute note. No dialogue, no lyrics.
Avoid: on-screen text, captions, subtitles, logos, borders, split screens, extra or duplicate characters, an ape-like body or white fur on any Yeti.
```

Format A beats and `Look and sound:` (story: Papa Yeti guards a basket of
apricots; `@Kesar Marten` keeps trying to steal them; two unlinked pika
spectators):

```text
Look and sound: Use a widescreen 16:9 picture with pale gravel terraces, apricot trees, clear blue sky, hard mountain sunlight, cool sky fill and grounded contact shadows. Preserve the stylized fur, elastic expressions and physical comedy. Give each gag a readable setup, action and reaction. Use clean cuts between the specified beats. Keep the action within the frame. No dialogue, captions, logos or generated text. Use only light orchard ambience and synchronized action sounds where specified.
0–2s: Wide eye-level view. Papa Yeti sits on a terrace wall on the left beside a wicker basket of apricots. Kesar Marten's ears and nose poke out of a hollow log on the right.
2–3s: Insert. A thin amber paw reaches out of the log toward the basket.
3–7s: Cut low and close. Kesar Marten springs, jaws wide. Track alongside as Papa Yeti leans over to pick up a fallen apricot and the basket slides along the wall the other way.
7–9s: Cut wide as Kesar Marten sails past the empty spot into a hanging bundle of drying hay. Cut to ground level beside Papa Yeti's feet as a round bristly mass of hay rolls down the terrace with an amber tail spinning out of it.
9–10s: Cut to the two pikas on the terrace above, mid-bite on apricot halves. End on their frozen chewing. Use a soft whoosh, a crackling hay crunch and gravel scuffs.
```

Format B with Yeti powers (story: a rockslide threatens a terrace village;
Papa Yeti holds the slope with super strength while Mama Yeti mends the cracked
water channel; `@Pema Weaver` is a villager he shelters):

```text
[0–2s] Long full shot, eye level, static camera. Loose boulders break from the scree on the right and roll toward the terrace, where Pema Weaver crouches beside her loom on the left third. Hard grey overcast light, dust kept low on the far slope, deep focus.
[2–4s] Hard cut to a medium close-up, low angle, static camera. Papa Yeti plants his feet, shuts his eyes, and snaps them open; ember-orange light gathers in both five-fingered palms held forward at chest height and rims his fur. Clear air around him, warm ember rim against the cool slope, shallow depth of field.
[4–7s] Match cut following the ember light into a full shot, side-on: Papa Yeti stands between the falling boulders on the right and Pema Weaver on the left, palms forward; the boulders slam to a stop against a wall of ember light a stride from his hands, his feet slide back through the gravel, the boulders shudder, then settle in a heap. Ember-orange bounce on the stones and his fur, deep focus.
[7–10s] Hard cut to a close-up, eye level, gentle push in. Papa Yeti lets out a long breath and his eyes return to their own colour as the light fades from his hands; Pema Weaver, on the left, looks up at him in wonder. End on his relieved smile. Soft warm light returning, shallow depth of field.
Audio: A rumbling slide of rock, a deep warm thrum like a struck singing bowl rising under low drums, a grinding crunch as the boulders stop, gravel scraping under his feet, a relieved exhale and a soft horn chord. No dialogue, no lyrics.
```
