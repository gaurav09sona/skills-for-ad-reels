# Snakes and frogs

Beside the four-legged rig ([ANIMALS.md](ANIMALS.md)): `src/serpent.js` (`CharSerpent`) for legless bodies, `src/hopper.js` (`CharHopper`) for leapers. Shipped: `snake`, `frog`.

```
puppet Sable = snake at 250
puppet Fern = frog at 780
0.0  Sable: slither(to=790, rise=0.8)
2.7  Fern: leap(to=1010)
3.1  Sable: strike(at=Fern)
```

All states take `for=`.

## Snake states

| State | Arguments | What it does |
| --- | --- | --- |
| `rest` | | lies breathing (holds) |
| `slither` | `to`, `speed`, `rise=0` | slides along its own track; neck lifts `rise` s before arriving |
| `coil` | | the head spirals inward, the body follows |
| `rear` | | head and neck rise in an S |
| `flick` | | three tongue flicks |
| `strike` | `at` | the S straightens toward where `at` was just before, then recoils |
| `look` | `at=front` | head pitches toward `at` (holds) |

`slither` and `coil` end in `rest`; `rear`, `flick` and `strike` end in `look`, keeping the S up. Each body point follows the head's path, so a later `slither` unwinds a coil.

## Frog states

| State | Arguments | What it does |
| --- | --- | --- |
| `sit` | | breathing, throat pulsing, blinks (holds) |
| `hop` | `to`, `height=0` | hops of about 1.3 lengths; `height` px per hop |
| `leap` | `to` | crouch, full extension, arc, front feet land first |
| `crawl` | `to` | slow diagonal walk |
| `croak` | `times=2` | the throat sac swells per croak |
| `tongue` | `at` | tongue to a name or x and back |
| `look` | `at=front` | eyes and a little pitch toward `at` (holds) |

Timed states end in `sit`. `turn` is the stage's flip.

## Body numbers

Px at scale 1. Snake:

| Number | snake | Meaning |
| --- | --- | --- |
| `length`, `thick` | 260, 16 | snout to tail; widest diameter |
| `neck`, `taper` | 0.6, 0.42 | neck width share; tapering tail share |
| `head`, `headWidth` | 23, 13 | head length and height |
| `wave`, `sway`, `depth` | 0.42, 0.055, 0.32 | bend length and half-width (lengths); rise of far bends |
| `rear`, `coil`, `turns` | 0.42, 0.85, 1.75 | share in the S; share coiled; coil turns |
| `speed` | 0.6 | default lengths per second |

Frog (shares of `length`):

| Number | frog | Meaning |
| --- | --- | --- |
| `length` | 50 | rump to snout |
| `thigh`, `shin`, `foot` | 0.52, 0.5, 0.64 | hind leg; foot = ankle to toe tip |
| `arm`, `fore`, `hand` | 0.2, 0.21, 0.13 | front leg |
| `eye`, `sitPitch`, `hipHeight` | 0.1, 24, 0.17 | eye radius; sitting tilt (degrees); hip height |
| `legWidth` | 1 | limb thickness |

## Make a new one

Copy `extras/puppets/snake.js` or `frog.js`; change numbers. A grass snake:

```js
(function (g) {
  const S = g.CharSerpent; if (!S) return;
  (g.CharPuppets = g.CharPuppets || {}).grasssnake = S.make({ name: 'grasssnake',
    body: { length: 320, thick: 13, speed: 0.8 },
    palette: { body: '#5f7a3a', bodyDark: '#435a26', band: '#2f3d1c' },
    pattern: { every: 0.04, width: 0.2, head: false } });
})(globalThis);
```

A squat toad:

```js
(function (g) {
  const H = g.CharHopper; if (!H) return;
  (g.CharPuppets = g.CharPuppets || {}).toad = H.make({ name: 'toad',
    body: { length: 56, thigh: 0.42, shin: 0.4, foot: 0.5, legWidth: 1.2 },
    palette: { skin: '#9a7b4f', skinDark: '#735a36', spot: '#5e4a2c' },
    spots: [[0.05, 0.15, 0.03], [0.2, 0.2, 0.025]] });
})(globalThis);
```

Snake `pattern`: `every` (band spacing), `width` (share of it), `from`, `depth` (down the side), `head` (dark cap). Frog `spots`: `[x, y, r]` in lengths, hip at 0, snout near x 0.88. Palette keys: see the shipped files; each colour has one `...Dark` shadow tone.

Then check, and look close: `node tools/sheet.cjs films/<film> s.png --n=14 --from=2 --to=3.2`.

**Known gaps.** Side view only; the coil is one spiral; leaps last 1.18 s and hops 0.69 s at any distance. Tests: `tests/serpent.test.cjs`, `tests/hopper.test.cjs`.
