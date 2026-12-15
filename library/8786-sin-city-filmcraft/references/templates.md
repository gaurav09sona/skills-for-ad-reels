# Delivery templates

## 0. Feature master index

```text
Project / version / date:
Target runtime / format / aspect / fps / language:
Production mode / resource band / schedule assumptions:
Audience / rating / distribution path:
Current script version:

Development canon
- Logline / theme question / ending:
- Character arcs:
- Narrator map:
- Sequence spine:
- Originality transformations:

Director canon
- Visual progression:
- Selective-color ledger:
- Camera/lens/movement rules:
- Performance and dialogue rules:
- Sound/music progression:
- VFX/AI method:
- Forbidden looks:

Production canon
- Scene ledger:
- Cast / wardrobe / makeup / wounds:
- Props / vehicles / locations / weather:
- Schedule / safety / VFX / sound / data status:
- Accepted takes/assets and observed end states:
- Open decisions / pickups / downstream impact:
```

## 0A. Feature sequence grid

| Seq | Runtime target | Dramatic goal | Viewpoint | Entering value | Pressure | Irreversible turn | Exit value | Character/narrator change | Visual state | Sound state | Production load |
|---|---:|---|---|---|---|---|---|---|---|---|---|

## 0B. Numbered scene ledger

| Scene | INT/EXT | Location/time | Pages/min | Characters | Function/value turn | Setup/payoff | Narration | Color event | Stunt/VFX/sound | Continuity in/out | Schedule notes |
|---|---|---|---:|---|---|---|---|---|---|---|---|

## 1. Style bible

```text
Project:
Format / duration / aspect ratio:
Audience experience:
Originality statement:

Story engine
- World/system:
- Protagonist code:
- Contradiction:
- Central dilemma:
- Cost of victory:

Visual contract
- Tonal masses:
- Midtone policy:
- Accent-color ledger:
- Shape motifs:
- Lens family:
- Camera movement triggers:
- Lighting sources:
- Texture / atmosphere:
- Forbidden looks:

Performance and language
- Narrator identity / reliability:
- Narration syntax and metaphor field:
- Dialogue tactics:
- Gesture scale / stillness rule:

Sound contract
- Environmental bed:
- Signature sound objects:
- Subjective sound rules:
- Music palette:
- Silence/thinning policy:

Originality locks:
Continuity locks:
```

## 2. Scene card

```text
Scene ID / location / time:
Function:
Value turn:
Audience viewpoint:
Narrator reliability:
Director intention:
Entry image:
Pressure action:
Decision:
Graphic rupture:
Consequence image:
Graphic premise:
Sound premise:
Accent-color meaning:
Continuity in/out:
```

## 3. Shot list

| ID | Narrative job | Start → trigger → action → end | Scale/angle/lens feel | Camera | Staging | Source light / tonal masses / accent | Sound | Edit | Locks / prohibitions |
|---|---|---|---|---|---|---|---|---|---|

After the table, add:

```text
Rhythm map:
Geography establishment:
Action fragmentation point:
Consequence hold:
VFX plates and references:
Safety / stunt requirements:
```

For a database-backed production, use `assets/production-shot-template.csv` as the canonical row and `scripts/storyboard_pipeline.py build-batch` to generate execution artifacts. Do not treat a Markdown shot table as canonical once image/video versions and accepted actuals begin changing.

### 3A. Shot state and asset lifecycle

```text
planned → storyboard_pending → storyboard_approved → video_pending/take_pending
→ conditional/revise/reject OR accepted → assembled → picture_locked

Planned start/end state:
Storyboard path/version/status/review:
Video/take path/version/status/review:
Observed first frame / decisive action / final frame:
Accepted actual:
Downstream continuity changes:
Pickup / VFX / ADR / Foley / grade requirements:
```

## 4. Storyboard image prompt

```text
Original [character role and distinct identity] in [new setting], at the exact beat [visible action and end state]. [Shot scale], [camera height/angle], [lens feel], [one composition rule]. Two or three dominant grayscale masses, motivated [source light], controlled midtone texture on [materials], selective [new accent color] meaning [dramatic function]. [Atmosphere and surface interaction]. Graphic-noir panel clarity, original production design. Preserve [identity/wardrobe/prop/screen direction]. Exclude copied characters, costumes, locations, props, logos, dialogue, and shot recreations from existing films; exclude muddy gray wash, uncontrolled color leakage, floating contact, soft matte edges, and unreadable hands.
```

## 5. AI-video shot prompt

```text
[Authority identity references]. Begin with [observable start state]. [One character] performs [single primary action] because [immediate objective], ending in [observable end state]. [Scale/angle/lens feel]; camera [one motivated move with stop point]. [Source light and tonal masses]; selective [accent] appears only on [semantic object]. [One environmental motion]. Sound: [spatial bed], [signature object], [short original line or no dialogue], [score behavior]. Maintain [face, wardrobe, prop hand, screen direction, weather, lighting direction]. Do not introduce future beats, extra characters, copied franchise imagery, additional camera moves, uncontrolled color, illegible anatomy, or text artifacts.
```

## 6. Lighting plan

| Setup | Story purpose | Motivated key | Negative fill / cutters | Edge/background separation | Atmosphere | Accent spill | Exposure priority | Composite notes |
|---|---|---|---|---|---|---|---|---|

## 7. Sound cue sheet

| TC / beat | Voice | Environment | Signature object/action | Score | Designed absence/subjective shift | Transition | Narrative job |
|---|---|---|---|---|---|---|---|

## 8. Review rubric

Score 0–2 for each:

- Original story strength without the look
- Viewpoint and moral pressure
- Two/three-mass graphic readability
- Semantic selective color
- Motivated lens, angle, and movement
- Dialogue/narration separation
- Performance through observable action
- Action geography and consequence
- Spatially coherent sound
- Composite/continuity integrity
- Absence of copied expressive elements

`0 = missing or contradictory; 1 = present but inconsistent; 2 = precise and functional.`

Fix the lowest-scoring category first. Change one primary variable per revision pass.

## 9. Department brief

```text
Department:
Script / scene range / version:
Story purpose:
Non-negotiable rules:
Full-film progression:
Scene-specific requirements:
Authority references:
Tests required:
Dependencies / handoffs:
Continuity fields:
Safety / legal / clearance constraints:
Deliverables / naming / review gate:
Open questions:
```

## 10. Daily production or generation batch

```text
Date / batch / scenes / pages:
Canon version:
Entering continuity:
Cast / identity / wardrobe / hair / makeup / wounds:
Props / vehicles / location / time / weather:
Director intention per scene:
Essential story coverage:
Graphic signature coverage:
Insurance coverage:
Lighting / camera / sound / VFX / AI references:
Safety constraints:
Priority order and simplification path:
Observed accepted end states:
Rejected/non-canon assets:
Pickups / missing plates / wild tracks:
Backups / turnover status:
```

## 11. Post-production tracker

| Scene/shot | Editorial status | Selected source | Handles | VFX version/status | VO/ADR | Sound/Music | Grade | Titles/Subtitles | QC | Master impact |
|---|---|---|---|---|---|---|---|---|---|---|

## 12. Feature completion report

```text
Development gate:
Preproduction gate:
Production gate:
Picture-lock gate:
VFX / sound / music / grade status:
Accessibility / credits / legal / clearance status:
QC findings:
Delivery specifications and masters:
Unresolved risks:
Final completion decision:
```
