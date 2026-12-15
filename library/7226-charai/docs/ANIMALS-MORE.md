# More animals: elephant, monkey, flying bird

Each is a source file (mechanics) plus a puppet file (numbers, palette, head). Every state takes `for=`; moving states take `to=` and `speed=` (px/s); `turn()` works for all.

## Elephant (`src/trunk.js`, `extras/puppets/elephant.js`)

Calls the four-legged rig (`src/quad.js`) for footfalls, leg IK and speed, with column legs and the walk gait only: never airborne.

```
puppet Tembo = elephant at 300
0.0 Tembo: walk(to=600)
+0  Tembo: flap(times=2)
+0  Tembo: trumpet()
```

| State | Arguments | What it does |
| --- | --- | --- |
| `stand` | | breathing, trunk sway, ear flaps |
| `walk` | `to`, `speed` (105) | slow walk, head nods |
| `charge` | `to`, `speed` (240), `swing=0` | fast walk, ears out; `swing=1` swings the trunk |
| `look` | `at=front` | head to a name, an x, `up`, `down` |
| `reach` | `at` | trunk tip to a name or x, sniffing |
| `curl`, `lift` | | trunk up under the chin; trunk forward and up to smell the air |
| `trumpet` | `times=1` | head up, trunk raised, ears out, a stamp |
| `flap` | `times=3` | ears flap on springs |
| `swing` | | a blow: wind up, whip forward, tip last |
| `threat` | | ears out, head high, a step forward and back |

Body numbers (px): `length` 190 (hip to shoulder joint), `chest` 125, `leg` 135, `head` 118, `neck` 20, `tail` 80, `trunk` 1.6 and `tusk` 0.55 (in heads), `ear` 1.15 (in heads), `walk` and `charge` speeds, `ramp` 1.0 s, `stride` 0.86 (step rate), `segs` 10 (trunk segments). Optional `face(p, B, C, kit)` draws marks in head space.

Adapt: an Asian-type elephant is `{ ear: 0.7, tusk: 0, head: 125 }`; a calf is `scale=0.45` on the puppet line.

## Monkey (`src/primate.js`, `extras/puppets/monkey.js`)

Long arms, short legs, a spring-rooted tail. On all fours: a diagonal-sequence walk (left foot, right hand, right foot, left hand), a lope when fast; planted hands and feet never slide.

```
puppet Miko = monkey at 200
0.0 Miko: run(to=560)
+0  Miko: sit()
2.0 Miko: pickup()
+0  Miko: hoot()
```

| State | Arguments | What it does |
| --- | --- | --- |
| `rest` | | on all fours (start state) |
| `walk` | `to`, `speed` (95), `legs=4` | knuckle walk; `legs=2` upright |
| `run` | `to`, `speed` (300) | bounding lope |
| `sit`, `stand` | | haunches; upright on bent legs |
| `scratch` | `where=head` | near hand, `head` or `side` |
| `pickup` | | picks up a fruit, looks at it, keeps it |
| `hoot` | `times=3` | pursed lips, head up |
| `leap` | `to`, `speed` (330) | crouch, arc, land hands first |
| `swing` | `to`, `speed` (260) | hang from a vine overhead, swing, drop |

Body numbers (px): `torso` 54, `chest` 30, `arm` [31, 31, 13], `leg` [24, 24, 17], `head` 30, `neck` 6, `tail` 115, `segs` 9, `runAt` 4.2 (leg lengths/s where the lope starts). The head reads `p.purse`, `p.jaw`, `p.blink`.

Adapt: a gibbon-like ape is `{ arm: [40, 40, 14], tail: 0.01 }`; a baboon is `{ arm: [30, 30, 12], leg: [30, 30, 18], tail: 50 }`.

## Flying bird (`src/wing.js`, `extras/puppets/eagle.js`)

Shoulder, elbow, wrist, fingered primaries, posed in 3D. `CharWing.beat(phase)`: the extended wing sweeps down as the body rises; the upstroke folds the hand at the wrist as the body sinks. Height comes from the bird's own timeline.

```
puppet Aru = eagle at 200
0.2 Aru: takeoff()
+0  Aru: fly(to=700, height=200)
+0  Aru: glide(to=950)
+0  Aru: land(to=1100)
```

| State | Arguments | What it does |
| --- | --- | --- |
| `perch` | | standing; after `land`, settling beats |
| `takeoff` | | crouch, push, heavy beats |
| `fly` | `to`, `height=170`, `speed` (230) | climbs to `height` px, then cruises |
| `glide` | `to`, `drop`, `speed` (200) | wings held, corrections, banks; loses `drop` px |
| `land` | `to`, `speed` (170) | descends, flares, legs forward, touches down |
| `flap` | | hover, or a display on the ground |

Body numbers (px): `body` 66, `depth` 30, `head` 24, `tail` 42, `leg` 34, `wing` [26, 34, 26] (humerus, forearm, hand), `primary` 54, `secondary` 34, `cruise` 170 (default height).

Adapt: a gull is `{ body: 50, wing: [24, 36, 34], primary: 40 }` with grey and white; a heron `{ leg: 60, wing: [30, 40, 30] }`.

Palettes: see the `C` object at the top of each puppet file (one shadow tone per colour). Known gaps: the ears spread as a flat cheat, banking is only a tilt, wings beat in unison.
