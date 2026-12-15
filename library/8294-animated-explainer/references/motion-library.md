# Motion library

A menu of named moves. Pick 2–3 per scene: one primary action, one support, one ambient. Adapt the
nearest move instead of inventing choreography. All times assume 60 fps and ease in/out unless noted.

## Selection rules

- The move must explain, not decorate. If removing it loses no meaning, remove it.
- One primary move per beat. Secondary motion supports it; it never competes.
- Alternate energy: hold → move → hold. Constant motion reads as noise.
- Big move gets a longer settle. Small move gets a shorter one.
- Reuse three to five moves across the film for coherence; introduce a new move only for a new idea.

## 1. Camera

| Move | Use | Recipe |
| --- | --- | --- |
| `establish` | open a new place | wide, 1.0 → 1.03 over 2–4 s, slow drift |
| `push-in` | importance, realization | 1.0 → 1.08–1.15 over 2–4 s, ease in-out |
| `pullback` | reveal scale | 1.15 → 0.95, decelerate near the end |
| `track` | follow a character | x follows subject, background at 0.3× |
| `parallax-dolly` | depth on a cut | far 6 px, mid 14 px, near 26 px, alternate direction |
| `crash-zoom` | one reveal only | 1.0 → 1.35 in 0.25 s, hold, settle 0.15 s |
| `tilt-reveal` | height or scale | y travel 8–12% with a slow ease |

Camera must never expose an empty border. Keep plates 15% oversized.

## 2. Text

| Move | Use | Recipe |
| --- | --- | --- |
| `word-cascade` | headline entrance | words at 0.05 s stagger, y +24 → 0, easeOut |
| `stamp` | verdict, label | scale 2.6 → 1, rotation −14° → 0, 0.35 s, power4.out |
| `mask-reveal` | editorial line | clip rect width 0 → 100%, 0.4 s, easeInOut |
| `highlight-sweep` | key term | accent bar width 0 → text width behind the word, 0.3 s |
| `count-up` | number | value lerps over 0.8 s, easeOut, last digit settles |
| `scramble-lock` | definition | random glyphs for 0.25 s, then lock left-to-right |
| `push-aside` | headline yields to content | old line slides −40 px and fades while cards enter |

Never animate body copy letter by letter. Titles only.

## 3. Character

| Move | Use | Recipe |
| --- | --- | --- |
| `idle` | always | body bob 2–4 px at 0.5 Hz, blink every 2.5–4 s |
| `point` | reference an object | wing rotates 1.1 rad over 0.35 s, tip overshoots 4° |
| `hop` | joy, emphasis | crouch 0.12 s, rise 10–20 px, land squash 1.06/0.94 |
| `startle` | surprise | recoil 8 px back + tilt 5°, settle 0.25 s |
| `lean` | attention | rotate 4–8° toward target, hold, return |
| `spin` | biggest win | 360° over 0.5 s, easeInOut, land with a 3° wobble |
| `flock` | crowd reaction | 3–7 small characters, staggered 0.08 s, same arc |
| `exit` | vacate a zone | slide + fade in 0.3 s, never leave a faded ghost |

Character emotion must change at least once per scene if the character is on screen.

## 4. Object and prop

| Move | Use | Recipe |
| --- | --- | --- |
| `pop-in` | object appears | scale 0.6 → 1.04 → 1.0, 0.3 s |
| `drop-weight` | physical arrival | fall from −300 px, land with squash 1.45/0.55, bounce 1 |
| `draw-on` | outlines, paths | dash offset length → 0, 0.4–0.8 s, linear |
| `assemble` | machine forms | parts fly from edges, stagger 0.06 s, click at the end |
| `morph` | related shapes | interpolate matched points over 0.5 s; only for same-family silhouettes |
| `shatter` | failure, consequence | 6–12 shards, seeded angles, gravity, fade before scene end |
| `orbit` | system diagram | rotate around a center, 6–12 s per revolution, constant speed |

## 5. Environment

| Move | Use | Recipe |
| --- | --- | --- |
| `drift` | sky, clouds | translate 10–20 px over the scene, linear, wrap |
| `weather` | mood | rain/snow/dust at two depths, slow and fast layers |
| `motes` | life | 20–40 particles, seeded, upward 6–20 px/s, alpha 0.1–0.6 |
| `glow-pulse` | energy source | radial alpha 0.35 → 0.55, 2–3 s period |
| `light-shift` | time or mood | background tint lerps over 1.5 s at a story beat |
| `sway` | plants, cables | sine 1–3° at 0.3–0.6 Hz, phase offset per instance |
| `machine-loop` | lab, factory | 3–5 parts at different periods; never sync them |

Ambient motion must not cross text bands.

## 6. Transitions

| Move | Use | Recipe |
| --- | --- | --- |
| `hard-cut` | new idea, new place | swap on the frame boundary |
| `color-wipe` | mood shift | solid fills over 0.35 s, next scene behind it |
| `object-wipe` | playful continuity | a large prop crosses the frame, masks the cut |
| `whip-pan` | energy between related shots | 0.25 s, outgoing smears 40 px |
| `iris` | focus, revelation | circle radius 0 → cover, 0.4 s |
| `zoom-through` | scale jump | push into a detail until it fills frame, cut inside |
| `match-cut` | poetic link | align a shape across shots, cut on the match |

Use two to four types per film. Repeated whip pans feel mechanical.

## 7. Diagram and data

| Move | Use | Recipe |
| --- | --- | --- |
| `node-reveal` | network, process | nodes pop 0.06 s stagger, edges draw after both endpoints |
| `bar-grow` | comparison | height 0 → value, 0.6 s, stagger 0.08 s, count-up label |
| `line-draw` | trend | dash reveal left → right, dot rides the tip |
| `flow-tracer` | cause and effect | a dot or glow travels the path; slow to 0.6× at labels |
| `exploded-view` | mechanism | parts separate 12–24 px on axes, labels appear last |
| `before-after` | consequence | same frame, wipe between states, hold both for 1 s |

Diagrams are allowed only when a physical illustration cannot show the idea faster.

## 8. Composition

| Move | Use | Recipe |
| --- | --- | --- |
| `population` | quantity | draw 20–200 tiny characters, not dots; two or three variants |
| `forced-overlap` | conflict | two objects try to occupy one slot; one dodges, fails, consequence pops |
| `fuse` | concept formation | N objects land in a row, morph into one symbol |
| `scale-contrast` | awe | one huge object, one tiny character, same frame, no zoom needed |
| `tableau` | act break | everything holds for 0.8–1.2 s with ambient motion only |
| `callback` | ending | recreate the opening composition with one changed element |

## Move budget example (60 s)

| Time | Beat | Primary | Support | Ambient |
| --- | --- | --- | --- | --- |
| 0–4 | hook | crash-zoom | stamp | motes |
| 4–11 | question | establish | word-cascade | drift |
| 11–20 | setup | track | point | machine-loop |
| 20–35 | explanation | exploded-view | flow-tracer | glow-pulse |
| 35–47 | consequence | scale-contrast | count-up | weather |
| 47–57 | twist | fuse | flash | motes |
| 57–60 | close | callback | mask-reveal | drift |

If a scene needs more than three moves, split the scene.
