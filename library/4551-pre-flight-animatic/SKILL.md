---
name: pre-flight-animatic
description: Pre-flight animatic — storyboard keyframe validation, 8 animatic types, per-keyframe data requirements for AI video generation, pacing validation, shot composition checklist, emotional arc verification, and commercial timing compliance
---

# Pre-Flight Animatic

The validation gate between storyboard and video generation. A pre-flight animatic assembles storyboard keyframes into a timed sequence to verify pacing, story flow, composition, emotional arc, and duration compliance before committing to expensive video generation. Each keyframe carries structured metadata that drives the AI generation parameters.

> **Note:** Motion animatics, 3D previs, live-action animatics, and virtual production previs are documented in the research catalog for future use but are NOT part of MVP implementation. MVP focuses on still animatic (storyboard keyframes) validation.

**Full research catalog:** `docs/research/animatics-previs-preflight-research.md`

## Animatic Types (Complete Taxonomy)

| # | Type | Description | MVP Status |
|---|------|-------------|------------|
| 1 | Still Animatic (Storyboard Animatic) | Static storyboard frames on timeline with rough audio | **MVP — Primary focus** |
| 2 | Motion Animatic | Storyboard frames with limited motion (parallax, gestures) | Future |
| 3 | 3D Previs Animatic | Full 3D scene with proxy models and virtual cameras | Future |
| 4 | Live-Action Animatic (Photomatic) | Rough live-action footage or photos as sequence | Future |
| 5 | AI-Generated Animatic | AI-generated storyboard frames assembled into timed sequence | **MVP — Generation method** |
| 6 | Editorial Animatic (Leica Reel) | Complete project from storyboard panels, full soundtrack | Future |
| 7 | Hybrid Animatic | Mix of hand-drawn, 3D, AI-generated, and live-action | Future |
| 8 | Ripmatic / Stealmatic | Found footage from other sources cut to approximate intent | Future |

## Per-Keyframe Data Requirements

Every storyboard keyframe must carry this structured data to drive AI video generation. This is the core of the pre-flight system — ensuring all information needed for generation is captured at the storyboard stage.

### Visual Parameters

| Field | Description | Example Values |
|-------|-------------|----------------|
| Shot type | Camera framing | ECU, CU, MCU, MS, MWS, WS, EWS, Aerial |
| Camera angle | Vertical angle | Eye-level, Low angle, High angle, Bird's eye, Worm's eye, Dutch/Canted |
| Camera movement | Movement during shot | Static, Pan L/R, Tilt U/D, Dolly in/out, Tracking, Crane, Steadicam, Handheld, Drone, Zoom |
| Lens focal length | Implied lens | Wide (14-24mm), Normal (35-50mm), Medium tele (85-135mm), Telephoto (200mm+) |
| Depth of field | Focus range | Deep (all sharp), Shallow (subject isolated), Rack focus (shift during shot) |
| Aspect ratio | Frame shape | 16:9, 9:16, 1:1, 4:5, 2.39:1, 1.85:1 |
| Composition | Frame layout | Rule of thirds, Center, Leading lines, Symmetry, Frame within frame, Negative space |

### Scene Context

| Field | Description | Example Values |
|-------|-------------|----------------|
| Location | Setting description | "Modern office interior", "Sunset beach", "City street at night" |
| Time of day | Lighting period | Dawn, Morning, Midday, Afternoon, Golden hour, Dusk, Night, Blue hour |
| Weather / Atmosphere | Environmental conditions | Clear, Overcast, Rainy, Foggy, Stormy, Snowy, Hazy, Smoky |
| Season | Seasonal indicators | Spring, Summer, Autumn, Winter |
| Interior / Exterior | Location type | INT, EXT, INT/EXT (transitional) |

### Lighting

| Field | Description | Example Values |
|-------|-------------|----------------|
| Key light direction | Primary light source | Front, Side (Rembrandt), Back (silhouette), Top, Under, Ambient |
| Key light quality | Light character | Hard (sharp shadows), Soft (diffused), Mixed |
| Color temperature | Kelvin or descriptive | 2800K (warm tungsten), 5600K (daylight), 8000K (cool shade) |
| Lighting ratio | Contrast level | 1:1 (flat), 2:1 (soft), 4:1 (dramatic), 8:1 (extreme) |
| Practical lights | In-scene light sources | Candles, lamps, screens, neon signs, streetlights, fire |
| Light motivation | Story reason for lighting | "Office fluorescents", "Sunset through window", "Headlights" |

### Color

| Field | Description | Example Values |
|-------|-------------|----------------|
| Dominant palette | 2-3 hex colors | #F5C242, #4A7C59, #8B4513 |
| Harmony type | From color-scripting skill | Complementary, Analogous, Monochromatic, etc. |
| Saturation level | Color intensity | Vivid, Moderate, Desaturated, Near-monochrome |
| Value key | Overall brightness | High-key, Mid-key, Low-key |
| Grading look | Named palette technique | Teal and Orange, Bleach Bypass, Neon Noir, etc. |

### Character / Subject

| Field | Description | Example Values |
|-------|-------------|----------------|
| Characters present | Who is in the frame | Character names/descriptions |
| Character action | What they're doing | "Walking toward camera", "Picking up phone", "Smiling at product" |
| Character emotion | Emotional state | From emotional-arc skill emotion taxonomy |
| Character position | Frame placement | Left third, Center, Right third, Foreground, Background |
| Wardrobe notes | What they're wearing | Key costume elements for consistency |
| Props in hand | Objects held | "Coffee cup in right hand", "Phone to ear" |

### Audio Cues

| Field | Description | Example Values |
|-------|-------------|----------------|
| Dialogue | Lines spoken during this keyframe | Exact text or "[no dialogue]" |
| Voice-over | VO text over this keyframe | Exact text or "[no VO]" |
| Music cue | Musical moment | "Upbeat begins", "Music swells", "Beat drop", "Silence" |
| Sound effects | Key sounds | "Door slam", "Car engine start", "Crowd murmur" |
| Audio mood | Overall sound character | "Tense underscore", "Quiet ambient", "Energetic" |

### Timing

| Field | Description | Example Values |
|-------|-------------|----------------|
| Duration | How long this keyframe's shot lasts | 2.5s, 1.0s, 4.0s |
| Start timecode | Position in overall timeline | 00:00:05.00 |
| End timecode | End position | 00:00:07.50 |
| Beat position | Where in the story structure | "Hook", "Problem", "Solution reveal", "CTA" |
| Transition in | How we arrive at this shot | Cut, Dissolve, Wipe, Fade from black, Match cut |
| Transition out | How we leave this shot | Cut, Dissolve, Wipe, Fade to black, Match cut |

### Continuity

| Field | Description | Example Values |
|-------|-------------|----------------|
| Screen direction | Subject movement direction | Left to right, Right to left, Toward camera, Away |
| Eyeline | Where characters look | Screen-right, Screen-left, Camera (direct address), Down |
| 180° line | Which side of the axis | "Camera stage-left of axis", "Neutral" |
| Match requirements | What must match from previous shot | "Same wardrobe", "Coffee cup now half-empty", "Sunset continuity" |

## Pacing Validation

### Shot Duration Guidelines

| Content Type | Average Shot Duration | Shots per 30s | Character |
|-------------|----------------------|---------------|-----------|
| Hypercut (energy drink, fashion) | 0.5-1.2s | 25-60 | Frenetic energy |
| Fast-cut (auto, sportswear) | 1.2-2.0s | 15-25 | Dynamic, exciting |
| Standard (consumer goods) | 2.0-3.0s | 10-15 | Balanced, clear |
| Measured (healthcare, financial) | 3.0-5.0s | 6-10 | Deliberate, trustworthy |
| Slow/Cinematic (luxury, fragrance) | 5.0-10.0s | 3-6 | Contemplative, prestigious |
| Long-take (brand anthem) | 10s+ | 1-3 | Immersive, theatrical |

### Pacing Checks

| Check | What to Verify | Pass Criteria |
|-------|---------------|---------------|
| Total duration | Sum of all keyframe durations | Matches target exactly (frame-accurate for broadcast) |
| Shot duration distribution | No shot too long or too short | Matches intended pacing style above |
| Breathing room | Pauses between action beats | Audience can process each beat |
| Hook speed | Opening keyframes | Attention captured within first 2-3 seconds |
| End card duration | Final keyframe(s) | CTA/brand lock visible for minimum 2 seconds |
| Rhythm variation | Alternation of fast/slow | Appropriate contrast creates energy, not monotony |

## Shot Composition Validation

| Check | What to Verify |
|-------|---------------|
| Rule of thirds | Key subjects on power points |
| Headroom | Appropriate space above heads |
| Lead room / Nose room | Space in the direction character faces/moves |
| Depth staging | Foreground, midground, background layers present |
| Eye-line match | Characters looking at each other correctly across cuts |
| 180-degree rule | Camera consistent on one side of action line |
| Screen direction | Movement direction consistent across cuts |
| 30-degree rule | Each setup varies ≥30° from previous (avoids jump cuts) |
| Aspect ratio safety | Key elements visible in ALL delivery ratios (16:9, 9:16, 1:1) |
| Product visibility | Product clearly visible and well-framed when featured |

## Story Flow Validation

| Check | What to Verify |
|-------|---------------|
| Cause and effect | Each shot logically follows the previous |
| Information delivery | Audience learns what they need when they need to |
| Character motivation | Clear why characters act |
| Conflict escalation | Tension builds appropriately |
| Resolution clarity | Payoff is satisfying and clear |
| Sound-off test | Visual story holds without audio |
| Audio-only test | Audio tells the story without visuals |
| 1.5x speed test | Core story still lands (if yes, may be too slow) |
| 0.75x speed test | Any moments feel better slower (pacing opportunities) |

## Emotional Arc Verification

| Check | Method |
|-------|--------|
| Opening hook | First 2-3 seconds capture attention |
| Tension build | Escalating stakes through middle |
| Emotional peak | Climax hits at correct moment (typically 2/3 through) |
| Resolution / release | Satisfying emotional landing |
| Brand moment | Emotional transfer to brand/product (commercial) |
| Arc shape match | Matches intended arc from emotional-arc skill |
| Beat sheet alignment | Every intended story beat communicated clearly |
| No dead spots | No unexplained pauses or empty moments |

### Emotional Arc Shapes (from research)

| Shape | Pattern | Best For |
|-------|---------|----------|
| Rags to Riches | Steady rise | Aspirational, transformation |
| Tragedy | Steady fall | PSA, awareness, drama |
| Man in a Hole | Fall then rise | Problem-solution (most commercials) |
| Icarus | Rise then fall | Cautionary, insurance |
| Cinderella | Rise-fall-rise | Comeback stories, brand redemption |
| Oedipus | Fall-rise-fall | Complex drama, prestige |

## Duration Compliance (Commercial)

| Format | Exact Duration | Primary Platforms |
|--------|---------------|-------------------|
| 6-second bumper | 6.00s (5.97s NTSC) | YouTube, programmatic |
| 10-second spot | 10.00s | Limited markets |
| 15-second spot | 15.00s (14.97s NTSC) | Instagram Stories, Facebook, TV |
| 20-second spot | 20.00s | PAL regions TV |
| 30-second spot | 30.00s (29.97s NTSC) | YouTube, TV, Facebook |
| 45-second spot | 45.00s | Select TV markets |
| 60-second spot | 60.00s (59.94s NTSC) | YouTube, TV, cinema |
| 90-second spot | 90.00s | Cinema, online |
| 120-second spot | 120.00s | Online, cinema |

## Music and Audio Sync Validation

| Check | What to Verify |
|-------|---------------|
| Hit points | Visual beats align with musical beats |
| Tempo match | Edit rhythm matches music BPM |
| Mood shifts | Music changes align with emotional turns |
| Dialogue clarity | Music doesn't compete with speech |
| Sound design cues | SFX punctuate key moments |
| Strategic silence | Pauses used effectively |
| VO pacing | Voice-over doesn't feel rushed |
| Word count fit | Script reads 2-3 seconds shy of total duration |
| Multi-language fit | Dialogue can be adapted for longer/shorter languages |

### Word Count by Duration

| Duration | VO Word Count | Words Per Minute |
|----------|--------------|-----------------|
| 6s | 8-15 | ~130-150 |
| 15s | 30-40 | ~130-160 |
| 30s | 65-85 | ~130-170 |
| 60s | 140-170 | ~140-170 |
| 90s | 180-220 | ~120-150 |
| 120s | 250+ | ~125-150 |

## Transition Validation

| Check | What to Verify |
|-------|---------------|
| Cut motivation | Every cut has a reason (new information, reaction, emphasis) |
| Match cuts | Visual continuity across edits |
| Transition type | Dissolves, wipes, hard cuts chosen appropriately |
| Jump cut avoidance | No jarring same-angle cuts (unless intentional) |
| Montage rhythm | Accelerating or decelerating as intended |
| Cross-cutting | Parallel action intercut at effective intervals |
| J/L cut feasibility | Audio transitions planned where needed |

## Pre-Flight Checklist

### Before Storyboard

- [ ] Script locked and approved
- [ ] Target duration confirmed
- [ ] Delivery specs confirmed (resolution, frame rate, aspect ratios)
- [ ] Brand guidelines reviewed
- [ ] Reference material collected (mood boards, style references)
- [ ] Shot list drafted from script

### Before Animatic Assembly

- [ ] All keyframes have complete metadata (all fields above)
- [ ] Storyboard approved by creative director
- [ ] All shots accounted for in storyboard
- [ ] Scratch dialogue recorded or AI-generated
- [ ] Temp music selected or AI-generated
- [ ] Timing estimates per shot documented
- [ ] Legal text drafted and placed (if commercial)

### Animatic Review

- [ ] Total duration is exact (frame-accurate for broadcast)
- [ ] Opening hook captures attention in first 2-3 seconds
- [ ] Story flow is clear with sound off
- [ ] Every story beat communicated clearly
- [ ] Emotional arc matches intent
- [ ] Music sync hits are aligned
- [ ] Dialogue pacing feels natural
- [ ] Legal text visible for required minimum duration (if commercial)
- [ ] Product/brand appears at approved moment (if commercial)
- [ ] CTA is clear and timed appropriately (if commercial)
- [ ] No dead spots
- [ ] Shot compositions follow framing rules
- [ ] Screen direction consistent
- [ ] Eye-line matches across cuts
- [ ] Transitions are motivated
- [ ] End card has sufficient duration
- [ ] Multi-format compatibility checked (16:9, 9:16, 1:1 if needed)

### Before Video Generation

- [ ] Animatic signed off by all stakeholders
- [ ] All keyframe metadata complete and validated
- [ ] Color script consistent across keyframes
- [ ] Character descriptions consistent across keyframes
- [ ] Location descriptions consistent across keyframes
- [ ] Continuity requirements documented
- [ ] Generation priority order determined (hero shots first)
- [ ] Platform delivery specs confirmed

## AI Generation Considerations

- The per-keyframe data structure IS the generation prompt seed — completeness prevents hallucination
- First 5 seconds are critical for skip-prevention — highest generation quality priority
- Product shots require the most visual consistency and accuracy
- Character consistency is enforced by referencing the same character description across all keyframes
- Color consistency is enforced by referencing the same palette hex values per scene
- Lighting consistency requires explicit temperature and direction per keyframe
- Each keyframe duration maps to video clip generation length
- Transitions between keyframes inform whether clips need to be generated with continuous motion or as discrete shots
