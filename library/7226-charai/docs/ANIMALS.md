# Animals

Four-legged animals are puppets built on `src/quad.js` (`CharQuad`): body numbers, a palette and a drawn head. The engine supplies skeleton, gaits, behaviours, springs and the simple parts (mane, antlers, horns, hump, stripes, spots). Shipped: `dog`, `cat`, `tiger`, `deer`, `lion`, `zebra`, `camel` (`bird`, `lamb`, `bear` are older hand-made puppets). Snake and frog are in [ANIMALS-OTHER.md](ANIMALS-OTHER.md); elephant, monkey and eagle in [ANIMALS-MORE.md](ANIMALS-MORE.md).

```
puppet Rex = dog at 300 [facing left] [scale=1]
2.0  Rex: trot(to=900)
+0   Rex: sit(wag=1)
5.0  Rex: look(at=Kai)
```

## States and arguments

Every state takes `for=` (seconds); moving states take `to=` and `speed=` (px/s).

| State | Arguments | What it does | Who has it |
| --- | --- | --- | --- |
| `stand` | | breathing, ear flicks, a slow look around | all |
| `walk` | `to`, `speed` | four-beat walk: LH, LF, RH, RF | all |
| `trot` | `to`, `speed` | diagonal pairs with a moment of suspension; a pace (both legs of one side) if `trot: 'pace'` | all |
| `gallop` | `to`, `speed` | rotary (cats, dogs) or transverse (hoofed) gallop; spine gathers and extends | `gallop` set |
| `bound` | `to`, `speed` | both hinds, then both fores, long flights | `bound: true` |
| `stot` | `to`, `speed` | stiff-legged leaps, all four feet together, tail up | `bound: true` |
| `stalk` | `to`, `speed` | big-cat stalk: low body, shoulder blades up, slow placed paws, still head; then `crouch` | `hunter: true` |
| `crouch` | `at=front` | belly low, eyes fixed; with `for=` over 1.2 s the rear wiggles in the last second | `hunter: true` |
| `pounce` | `to`, `gap` | gather, spring, fly level with the fore legs reaching, land front feet first; `to=Name` stops `gap` short (default 0.8 body lengths) | `hunter: true` |
| `chase` | `Name`, `for=3`, `speed`, `close`, `gap` | runs after a moving animal: `speed=` px/s, or `close=` px/s faster (+) or slower (-) than the target over the run; stops `gap` px short (default 0.7 body lengths); never passes it | all |
| `flee` | `from=Name`, `for=2.5`, `speed`, `to` | runs away from a thing at the animal's fast gait (`body.flee` picks it: the deer bounds) | all |
| `startle` | | freeze, head and ears snap up, a stiff jump on the spot, tail up (white flag if `flag`); 0.9 s | all |
| `graze` | | muzzle to the grass (the neck finds the ground for any leg length), tugs and chews; every 4 s the head comes half up | `graze` (default for hoofed) |
| `sit` | `wag=0` | hind end down first, a front paw squares up, the chest settles; `wag=1` swings the tail side to side; the cat curls its tail round its paws | paw animals |
| `lie` | | hind end first, then the front legs (hoofed animals fold them under) | all |
| `getup` | | front first, then the hind end | all |
| `sniff` | | nose to the ground, twitching | all |
| `look` | `at=front` | head to a name, an x, `up`, `down` or `front`, in the current posture | all |
| `bark` / `meow` / `roar` | `times`, `at` | the voice, in the current posture; `roar`: draw back, then the head thrown forward with the jaw wide | `voice` |
| `wag` | | stand and wag (side to side) | unless `wag: false` |
| `stretch` | | front down, rear up, a yawn | paw animals |
| `shake` | | whole-body shake | all |
| `turn` | | face the other way | all |

`look(Kai)`, `bark(3)`, `chase(Deer)`, `flee(Tiger)` work too. Timed states return to `stand`.

**Postures.** `look` and the voice keep the posture they start from: a sitting dog barks sitting, a lying cat looks up lying, a crouched tiger roars crouched, and when they end the animal stays in that posture. Only a moving state, `stand`, `getup` or another state stands it up.

**Chase and flee.** The stage asks the state for its goal when the line starts, from where the target will be. Write the target's move first (an earlier line), then the chase: `2.6 Doe: flee(from=Tig, for=2.4)` then `2.9 Tig: chase(Doe, for=2, close=-120)`. A chase with a negative `close` falls behind; a positive one closes but stops `gap` short.

**Gait from speed.** The gait follows the real speed in leg lengths per second, not the state name: walk below `trotAt`, trot (or pace) below `canterAt` (if set), canter below `gallopAt`, else the gallop. `stalk`, `bound`, `stot` (and `flee` with `body.flee`) force their own gait above a walking speed. Every move starts and ends with walking steps; a move that starts as the last ends keeps its speed; a planted foot keeps its place until its leg lifts. When all four feet are off the ground the body flies on a ballistic arc, so a bound or stot leaps as high as its flight time allows.

## Gaits and footfalls

Near = the animal's right side (towards the viewer when it faces right). The phases are the touchdown times in one cycle.

| Gait | Order of touchdowns | Duty | Use |
| --- | --- | --- | --- |
| walk | LH, LF, RH, RF (four beats) | 0.64 | all |
| stalk | as the walk, one paw at a time, three always down | 0.8 | big cats |
| trot | LH+RF, RH+LF (two beats, suspension) | 0.4 | dog, horse, deer, zebra |
| pace | LH+LF, RH+RF (lateral pairs) | 0.44 | camel, giraffe (`trot: 'pace'`) |
| canter | LH, RH+LF, RF (three beats) | 0.4 | hoofed (`canterAt`) |
| gallop rotary | LH, RH, RF, LF | 0.27 | cats, dogs (`gallop: 'rotary'`) |
| gallop transverse | LH, RH, LF, RF | 0.27 | hoofed (`gallop: 'transverse'`) |
| bound | LH+RH, then LF+RF, long flight after the hinds push | 0.22 | deer escape |
| stot | all four together, stiff legs | 0.3 | deer alarm |

`CharQuad.footfalls(body, speed, force)` returns the order for a body at a speed (force: `'stalk' 'bound' 'stot'`).

## Body numbers

All numbers are px at scale 1; the shoulders face +x.

| Number | Dog | Cat | Tiger | Deer | Meaning |
| --- | --- | --- | --- | --- | --- |
| `length` | 112 | 72 | 150 | 112 | hip joint to shoulder joint |
| `chest` | 46 | 31 | 62 | 44 | chest depth |
| `leg` | 64 | 33 | 66 | 92 | ground to chest bottom (or `height` = leg + chest) |
| `head`, `neck`, `tail` | 42, 44, 56 | 32, 16, 68 | 50, 34, 100 | 40, 58, 16 | lengths; the tail has five spring segments |
| `tailWidth`, `tailCarry` | [0.26, 0.1], 18 | [0.34, 0.24], 40 | [0.2, 0.15], -30 | [0.34, 0.2], 50 | root and tip width in chests; rest angle |
| `neckAngle`, `headAngle` | 50, -10 | 38, -6 | 24, -8 | 62, -18 | neck carriage relative to the back; head, absolute |
| `neckThick`, `neckBend` | 1, 0 | 1, 0 | 1.1, 0 | 0.7, 0 | neck width factor; bend in degrees (camel: an S, about 25) |
| `tuck`, `thick`, `paw` | 0.6, 1, 1 | 0.35, 1.15, 1 | 0.25, 1.2, 1.25 | 0.4, 0.9, 1 | belly tuck-up 0..1; limb and foot size |
| `foot` | `paw` | `paw` | `paw` | `hoof` | `hoof`: long cannon bones, thin lower legs, small hooves, legs fold under when lying |
| `mass` | - | - | 200 | 70 | kg; sets real size, so stride frequency, jump height, bounce and speed-up time scale with weight |
| `ear` | `drop` | `prick` | `round` | `leaf` | `prick fold drop round leaf none` (shapes for `kit.ear`) |
| `gallop`, `canterAt` | `'rotary'` | false | `'rotary'` | `'transverse'`, 8 | fast gait; canter threshold (leg lengths/s) |
| `trot`, `trotAt`, `gallopAt`, `ramp` | `'trot'`, 4.6, 11 | 5.2, -, 0.4 | 4.2, 9.5 | 4, 12 | `'pace'` for camels; thresholds; `ramp` = s to reach speed (from `mass` if unset) |
| `hunter`, `bound`, `graze`, `flee` | | | true | -, true, true, `'bound'` | state sets: stalk/crouch/pounce; bound/stot; graze; the gait `flee` forces |

Bones come from these: paw legs have upper arm, forearm, pastern (elbow back) and thigh, shin, hock (stifle forward); hoof legs have a short upper arm and forearm over a long cannon (36 % of `leg` in front, 46 % behind), sized so every leg reaches the ground at any body numbers.

Horse-like `{ length: 170, chest: 70, leg: 120, neck: 80, head: 70, tuck: 0.3, foot: 'hoof', mass: 450, gallop: 'transverse', canterAt: 6 }`. Camel-like `{ length: 160, chest: 66, leg: 140, neck: 110, neckBend: 25, neckAngle: 20, foot: 'hoof', trot: 'pace', mass: 500, hump: { size: 0.7 } }`. Lion-like: the tiger's numbers with `mane: { style: 'ruff', size: 1.1 }`, `voice: 'roar'` and no pattern.

## Parts and patterns

Parts are body fields; colours come from the palette (each with one darker tone for the far side).

| Field | Example | Drawn | Palette |
| --- | --- | --- | --- |
| `mane` | `{ style: 'ruff', size: 1 }` / `{ style: 'crest', size: 1 }` | ruff: a jagged collar round the neck and the back of the head (lion); crest: short upright hair along the top of the neck (zebra, horse) | `mane`, `maneDark` |
| `antlers` | `{ points: 4, size: 1.2, at: [0.24, -0.34], width: 0.07 }` | a beam that sweeps back and up then forward, a brow tine, `points - 1` tines; the far antler is drawn behind the head | `antler`, `antlerDark` |
| `horns` | `{ shape: 'curve', size: 0.8, at: [0.3, -0.34] }` | `curve` (back, gazelle, ibex), `hook` (out, up and in: cattle, buffalo), `straight` (long, back: oryx) | `horn`, `hornDark` |
| `hump` | `{ n: 1, size: 0.6, at: 0.55 }` | one or two humps on the back (`at`: 0 hip to 1 shoulder; `size` in chests); they ride the spine | coat |
| `pattern` | `{ type: 'stripes', n: 11, width: 0.11, full: false, legs: true, neck: true, tail: true }` | stripes across the trunk that follow the spine as it bends (`full: true` runs them to the belly: zebra), bands on the thighs, forearms, neck and tail rings | `stripe`, `stripeDark` |
| `pattern` | `{ type: 'spots', n: 16, size: 0.07 }` / `'rosettes'` | spots placed once per animal (from `seed`) and carried with the body | `stripe`, `spotInner` |

`at` points are in head lengths in head space. Draw anything else (a face, cheek ruffs, a white rump) in `head` or `marks`.

## Make a new animal

Copy `extras/puppets/cat.js` (paws) or `extras/puppets/deer.js` (hooves) to `extras/puppets/<name>.js`, then:

1. Set body numbers and `palette` (`coat`, `coatDark` = the one shadow tone, `paw`, `pawDark`, `hoof`, `hoofDark`, `tailTip`, `belly`, `stripe`, `mane`, `antler`, `horn`, `flag` = tail colour while flagged up).
2. Draw `head(p, B, C, kit)`: origin at the back of the skull, muzzle +x, y down, px. Read `p.jaw` (0..1; a roar opens it fully), `p.blink`, `p.squint`, `p.ear`, `p.earFar`, `p.tongue`, `p.eye`, `p.flag`. Kit: `blob`, `limb`, `band`, `ell`, `ear(type, at, size, angle, fill, inner)`, `r1`, `antlers`, `horns`.
3. Optional `headFar`, `marks` (trunk patches via `kit.at(s, sAbs, h)`: s 0 hip to 1 shoulder, h in chests), `collar`.
4. Options: `voice: 'bark'|'meow'|'roar'`, `curl`, `wag: false`, `stretch: false`, `pant`, `flag` (tail flags up on startle and flight), `tailRun` (tail angle added at speed), `seed`.
5. Check, then look at one stride: `node tools/sheet.cjs films/<film> s.png --n=14 --from=2 --to=2.7`.

A minimal complete animal:

```js
// extras/puppets/fox.js
(function (g) {
  const Q = g.CharQuad; if (!Q) return;
  const head = (p, B, C, k) => {
    const s = B.head;
    return k.ear('prick', [0.15 * s, -0.3 * s], 0.5 * s, -10 - p.ear, C.coat) +
      k.blob([[0, 0.1 * s], [0.1 * s, -0.3 * s], [0.5 * s, -0.3 * s], [1.1 * s, 0], [0.5 * s, 0.2 * s]], C.coat) +
      `<circle cx="${k.r1(0.5 * s)}" cy="${k.r1(-0.12 * s)}" r="${k.r1(0.05 * s)}" fill="#222"/>`;
  };
  (g.CharPuppets = g.CharPuppets || {}).fox = Q.make({ name: 'fox', head, voice: 'bark',
    body: { length: 90, chest: 34, leg: 44, head: 36, neck: 26, tail: 70, tailWidth: [0.4, 0.3], tailCarry: 5, mass: 7, gallop: 'rotary', hunter: true },
    palette: { coat: '#c8642c', coatDark: '#9a4a1f', paw: '#3a2a22', pawDark: '#2a1e18', tailTip: '#f3ece0' } });
})(typeof globalThis !== 'undefined' ? globalThis : this);
```

Use: `puppet Red = fox at 200`.

Puppet contract additions (all puppets): `pose(state, since, t, ctx)` gets `ctx = { x, y, facing, args, path(t), moves, place(name), change, changes }`; a state may set `blend`, `args`, `pos` (the key a positional argument fills), a `dur` function and `aim(args, me, t0, track)` -> `{ to, for, speed }` (the stage calls it when the line starts; `track(name)` gives a target's position at any time); moves carry their `state`; a puppet may set `ease(u, move, moves)`. Tests: `tests/quad.test.cjs`.

**Known gaps.** Side view only: a wag swings out of the picture and back, drawn as a shortening tail. No slopes, no turns in the air, no contact between animals (a chase never catches). Far legs are a flat shade. A pounce at a moving target aims where it will be 0.9 s later.
