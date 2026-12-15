# Observed analysis of the supplied films

## Contents

1. Source and method
2. Shared directing system
3. Cinematography and frame language
4. Storyboarding and editing
5. Dialogue and performance
6. Visual design and effects
7. Sound and music
8. Differences between the two films
9. Transferable lessons

## 1. Source and method

The analysis was built from the two user-supplied local files, broad whole-film contact sheets, contiguous 32-second samples, and three 180-second cut-detection samples per film.

| Source | Supplied cut | Technical facts |
|---|---|---|
| Film 1 | Unrated recut/extended RMVB | 02:21:45, 1280×720, about 23.98 fps, stereo HE-AAC, no embedded subtitle stream; visible bilingual subtitles are burned into the image |
| Film 2 | 2014 MP4 | 01:42:08, 1920×1080, 23.976 fps, HEVC, stereo AAC, no embedded subtitle stream; visible bilingual subtitles are burned into the image |

Measured cut samples used a scene-change threshold of 0.28. They are comparative samples, not authoritative average-shot-length measurements:

| Sample | Detected cuts / 180 s | Mean interval | Median interval |
|---|---:|---:|---:|
| Film 1 dialogue | 26 | 6.55 s | 5.59 s |
| Film 1 middle | 49 | 4.45 s | 2.84 s |
| Film 1 late | 30 | 6.04 s | 3.13 s |
| Film 2 dialogue | 56 | 3.27 s | 2.42 s |
| Film 2 middle | 69 | 2.96 s | 2.04 s |
| Film 2 late | 52 | 3.50 s | 2.59 s |

Interpretation: the sampled second film cuts more conventionally and more frequently. The first film permits longer graphic holds and monologue-weighted close-ups, then compresses sharply during violence or revelation. Encoding, thresholds, fades, flashes, and internal chapter credits can affect detection.

The later full-cut storyboard indexing pass produced a much denser, cut-by-cut database. These figures describe the supplied cuts and the current detection/indexing configuration; they are stronger whole-cut measurements than the sparse samples, but remain algorithm-dependent:

| Database | Indexed shots | Indexed duration | Mean duration | Median | P25 | P75 | Representative frames |
|---|---:|---:|---:|---:|---:|---:|---:|
| Film 1 | 1,869 | 8,505.283 s | 4.551 s | 2.503 s | 0.834 s | 4.838 s | 1,869/1,869 |
| Film 2 | 1,573 | 6,128.123 s | 3.896 s | 2.336 s | 1.502 s | 4.046 s | 1,573/1,573 |

The combined database contains 3,442 indexed shots and 3,442 representative frames. It also contains per-shot timecode, pixel statistics, OCR fields, scene alignment, and reproduction guidance. Authority is mixed: timecodes/durations/pixel values are measured; frames are extracted; OCR is machine-assisted; in the current database pass camera movement is inferred from a representative frame plus scene rhythm; focal length, aperture, shutter, ISO, support, performance, lighting, and sound are reproduction suggestions rather than original production metadata.

Current assisted OCR text appears in 1,102 Film 1 rows and 606 Film 2 rows. Treat it as a search/review aid, not a verified transcript. Likewise, database accent labels can be contaminated by burned bilingual subtitle color, credits, compression, and small non-story chroma; use the measured `chroma_ratio` and human frame review before assigning dramatic meaning.

A separate 48-frame whole-film sampling pass produced these pixel-level indicators. Burned subtitles, credits, and sampling position affect them, so use them as evidence of magnitude rather than a color-grade specification:

| Source | Mean luma (0–255) | Pixels below luma 24 | Pixels above luma 232 | Strong chroma pixels |
|---|---:|---:|---:|---:|
| Film 1 | 41.75 | 58.74% | 1.91% | 2.51% |
| Film 2 | 33.37 | 66.87% | 0.49% | 0.90% |

Both cuts are dominated by deep black and extremely sparse color. In this sampling, Film 2 carries more total black area, while Film 1 uses a larger share of pure white and visible chromatic accents.

## 2. Shared directing system

Both films work as subjective graphic noir rather than photographic realism. The world is shaped by damaged memory, moral certainty, lust, dread, and revenge. Camera, background, color, and sound frequently describe a character's internal verdict rather than neutral physical reality.

Core system:

- Moral conflict is simplified into forceful visual oppositions: exposed/hidden, predator/prey, loyalty/betrayal, clean/corrupt.
- Stories are modular and often feel like linked graphic novellas. Voice-over bridges time, location, and interior thought.
- Frames behave as comic panels: one dominant silhouette, compressed depth, graphic diagonals, and decisive black-to-white edges.
- Dialogue scenes alternate sculpted close-ups with strongly staged two-shots; action fragments into emblematic impacts, weapons, eyes, wounds, vehicles, and consequence images.
- Violence is frequently iconized through white flashes, silhouettes, selective color, cutaway detail, and intensified sound.
- A single color accent may function as identity, danger, memory, desire, contamination, or moral evidence.

## 3. Cinematography and frame language

### Composition

- Large black negative spaces isolate figures and make entrances/readjustments feel like ink appearing on a page.
- Windows, doorways, blinds, brick, rain, stairways, car frames, and rooftops create hard internal borders.
- Faces are often split into readable and unreadable halves. Eye light may remain after most facial information disappears.
- Characters are frequently held at frame edges or against a white portal, making power and exposure instantly legible.
- Low angles monumentalize violent or morally certain figures; high angles convert bodies into diagrams of captivity or consequence.
- Extreme close-ups of eyes, mouths, hands, weapons, cards, wounds, and objects act as graphic inserts rather than naturalistic coverage.
- Wide, slightly distorted close proximity gives bodies weight and grotesque presence; longer-feeling portraits flatten backgrounds into panels.

### Camera movement

- Static or nearly static tableaux carry threats, confessions, and narration.
- Push-ins accompany recognition, temptation, or a tightening decision.
- Lateral tracking and vehicle movement create momentum while backgrounds remain simplified.
- Abrupt changes of scale often substitute for elaborate camera choreography.
- Moves tend to terminate on a designed composition, not drift continuously.

### Lighting

- Key light is hard and directional, often motivated by windows, blinds, street lamps, headlights, practical lamps, lightning, or a luminous background.
- Fill is aggressively withheld. Faces can fall into full black while edges remain white.
- Backlight, rain light, and wet-down reflections separate bodies from black environments.
- Blown whites are accepted as graphic masses; crushed blacks are used intentionally, not treated as missing detail.
- Midtones are selective. Skin, smoke, brick, fabric, and wet metal receive enough gray texture to prevent the image from becoming a flat threshold effect.

## 4. Storyboarding and editing

### Panel logic

Scenes commonly move through:

`establish a moral arena → isolate the player who holds power → insert the object or look that changes knowledge → break the graphic pattern → hold on consequence`

The storyboard is designed around readable key panels. In-between motion serves the arrival at those panels.

### Coverage logic

- Dialogue begins with spatially explicit two-shots or over-shoulders, then isolates each person as hidden motives surface.
- Clean singles may use sharply different background values to show unequal power.
- Inserts are not neutral information; they arrive when an object acquires moral or tactical meaning.
- Reaction shots frequently receive more weight than the revealed event.
- Action establishes direction and objective before fragmenting into short impacts.

### Edit punctuation

- Hard cuts dominate confrontation and action.
- White or black flashes, lightning, muzzle flare, impact silhouettes, and graphic match cuts hide spatial discontinuity while increasing force.
- Dissolves and layered images mark memory, seduction, intoxication, or unreliable perception.
- Narration and ambient sound bridge otherwise discontinuous locations.
- Long pre-action holds create pressure; dense bursts discharge it; a final still or slow image makes consequence land.
- Film 1's supplied extended cut visibly includes chapter-like credit blocks, reinforcing novella segmentation.

## 5. Dialogue and performance

### Narration

- First-person voice-over is confessional but declarative: sensory fact becomes judgment, then self-indictment or threat.
- Sentences favor concrete objects, bodily sensation, weather, streets, weapons, and moral labels.
- Syntax is compressed, rhythmic, and parallel. Comparisons are tactile and often violent.
- Narrators may sound certain while images reveal obsession, denial, fantasy, or damaged memory.
- Voice-over compresses travel and backstory, but its strongest use is to contradict or darken what the face refuses to show.

### Spoken dialogue

- Spoken lines are shorter and more tactical than narration: bait, denial, threat, bargain, command, deflection.
- Exchanges often function as contests over who names reality.
- Repetition and blunt nouns replace elaborate explanation.
- A scene may end on a refusal, look, weapon movement, door, drink, or step rather than a verbal punch line.

### Performance

- Stillness is power. Dominant characters conserve movement and let posture, eyeline, or a hand action carry menace.
- Physicality is slightly sculptural: squared shoulders, deliberate turns, sudden bursts, visible exhaustion and damage.
- Seduction and deception use controlled proximity, gaze, breath, and object handling rather than broad emotional display.
- Supporting performances can be grotesque or heightened, but central emotional turns usually land through a small reaction in close-up.

## 6. Visual design and effects

- Achromatic design is structural, not a filter. Costumes, sets, props, makeup, and lighting are chosen for value separation.
- Selective color is sparse and semantic: a garment, hair, eyes, blood, flame, signage, or object becomes a story token.
- Many spaces read as constructed or composited environments. This is an inference from edge control, simplified depth, repeated atmospheric layers, and graphic backgrounds—not a claim about a specific shot's production method.
- Rain, snow, smoke, dust, sparks, headlights, and window grids create moving texture against static black masses.
- Blood and bodily damage may be white, red, or silhouette, shifting gore into emblematic mark-making.
- Vehicles and architecture are framed as black shapes with bright contours, emphasizing motion and danger over material realism.

Avoid the common imitation failure of applying a black-and-white grade to ordinary coverage. The style depends on preplanned silhouettes, value-separated wardrobe/sets, controlled edges, graphic staging, and semantic accent color.

## 7. Sound and music

- Close, dry narration sits at the center, often with a continuous low-density environment beneath it.
- Rain, engines, tires, room tone, electricity, ventilation, distant sirens, and city wash glue highly artificial images into a coherent space.
- Gunshots, punches, blades, glass, doors, and vehicle impacts are selective and oversized. The loudest sounds usually coincide with changes of power or irreversible consequence.
- Music uses noir-associated harmonic colors, low pulses, percussion, guitar/brass-like gestures, and sustained tension rather than a single continuous theme.
- Sound frequently anticipates an entrance or continues across a graphic cut.
- True digital silence is uncommon in the tested samples; perceived silence is more often a thinning of ambience and score before one privileged sound.
- Subjective sound—ringing, narrowed bandwidth, heartbeat-like pulse, muffled world, or memory wash—can mark injury, intoxication, obsession, or dissociation.

## 8. Differences between the two films

| Dimension | Film 1 supplied cut | Film 2 supplied cut |
|---|---|---|
| Graphic severity | More frequent pure-white portals and binary silhouettes; sampled highlights are more extreme | Larger sampled black coverage, cleaner faces, controlled gray texture and polished dimensionality |
| Rhythm | Longer portrait holds and monologue spans, punctuated by abrupt bursts | Faster sampled cutting and more conventional dialogue coverage |
| Structure | Strong novella/chapter segmentation in this extended cut, including internal credits | More continuous feature flow among interwoven plots |
| Selective color | Feels rarer and more emblematic | Appears somewhat more distributed and digitally integrated |
| Space | Often aggressively flattened into ink-like panels | Retains more depth cues and polished environment continuity |
| Overall effect | Raw, severe, confrontational, closer to a moving graphic page | Smoother, faster, more conventionally cinematic while keeping the graphic-noir shell |

## 9. Transferable lessons

1. Start with viewpoint and moral pressure, not a monochrome preset.
2. Design the key panel first, then choreograph motion into and out of it.
3. Give black, white, gray, and accent color separate dramatic jobs.
4. Let narration reveal the character's distortion; let dialogue negotiate immediate power.
5. Establish action geography, then abstract impacts into graphic fragments.
6. Use sound continuity to make visually discontinuous panels feel like one world.
7. Hold long enough after the violent or moral decision for consequence to register.
8. Keep the new film original by changing world, character engine, dilemma, and at least one major formal rule.
