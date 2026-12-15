# Looks

A look is decided once and applied to every beat: the background each scene sits on, the colours of the beat-cut
panels, the type, the motion signature (which physics words land and leave with, how hard the shake, confetti or
not) and the transition set. The same `scenes.json` reads as six different films. Try one without editing the brief:
`node build.mjs --look neon-night`. List them: `node build.mjs --looks`. They live in `LOOKS` near the top of
`build.mjs`.

Every look has themes (token sets for one background: `bg`, `fg` text, `fg2` secondary text, `acc` accent fill,
`onacc` text on the accent, `alarm` the problem colour). The build computes a readable version of the accent and
the alarm for text on each background (at least 3:1 for large type) and prints `contrast:` for every pair it uses.

## Choosing

| the site / the brief | look |
|---|---|
| a launch, "make it loud", a studio or a brand without a strong palette | **Poster Bold** |
| a dark site with one bright accent; apps, SaaS, "techy" | **Neon Night** |
| a light site, a serif, education, services, advice, calm confidence | **Cream Editorial** |
| black, white and red; data, finance, enterprise, "serious" | **Mono Swiss** |
| AI, developer tools, data, infrastructure; navy and electric colours | **Signal Dark** |
| a distinctive identity (its own colours and a display font on Google Fonts), "use my colours" | **Brand** |

When the site's colours and the brief disagree, the brief wins. Energy, loudest first: Poster Bold, Neon Night,
Signal Dark, Mono Swiss, Brand (depends on its borrowed motion), Cream Editorial.

## 1. Poster Bold (`poster-bold`)

- **Colours.** ink `#0C0C11`, paper `#F2EFE6`, cream `#ECE8DC`, red `#F4472B`, blue `#2232F5`, lime `#D9FB33`. Every
  scene one flat colour. Themes: `ink`, `cream`, `blue`, `lime`, `red`.
- **Scenes.** hook and problem on ink, the answer on blue, titles on lime, screens on cream with blue / red / ink
  worlds, the lockup on red.
- **Beat cuts.** red slam, ink accel, cream rise (condensed, blue), blue decel with a red full stop.
- **Type.** Archivo 900 extended (wdth 112), accent words in Instrument Serif italic, mono labels.
- **Motion.** drop and squash in the answer half, slams in the problem; words leave by scatter; 24px shake on the
  crash; chromatic fringe on the hardest slams; confetti.
- **Transitions.** whip, cut, flash in rotation; iris at the turn; truchet into the product; whip into the lockup.
- **Never.** Gradients, glows, soft fades, a sixth colour. Poster Bold ignores the brand accent: its palette is the look.

## 2. Neon Night (`neon-night`)

- **Colours.** night `#0A0A0A`, surface `#161616`, cream text `#F5EADB`, neon accent `#D4FF3B` (the brand accent can
  replace it: `"useBrandAccent": true`), coral `#FF5F57` for the problem. Themes: `night`, `surface`, `accent`, `paper`.
- **Scenes.** almost everything on night, the race on paper, the lockup on the accent.
- **Type.** Archivo 900 at normal width, accent words in serif italic.
- **Motion.** springs: drops and pops; words leave by pop (swell, collapse); 16px shake; confetti.
- **Transitions.** whip, push up, whip, cut; iris at the turn and into the product.
- **Never.** A second accent; the coral after the turn.

## 3. Cream Editorial (`cream-editorial`)

- **Colours.** paper `#F2EFE6`, ink `#14130F`, accent blue `#2232F5` (brandable), deep red `#C8321B` for the problem.
  Themes: `paper`, `ink`, `accent`.
- **Scenes.** paper everywhere, the versus on ink, the answer and the lockup on the accent.
- **Type.** Instrument Serif italic headlines; the accent word in condensed Archivo 800 (wdth 70); mono labels.
- **Motion.** rise and drop, no shake, no fringe, no confetti; words leave by a whip up.
- **Transitions.** push up, cut, whip, cut; iris at the turn; truchet into the product.
- **Never.** Neon, confetti, anything that shakes.

## 4. Mono Swiss (`mono-swiss`)

- **Colours.** off-white `#F3F3F0`, black `#111111`, signal red `#E3261B` (brandable). Themes: `white`, `black`, `signal`.
- **Type.** Archivo 900 condensed (wdth 66), UPPERCASE everything, the accent in the same face in the signal colour.
- **Motion.** no bounce anywhere: rises and slams; words leave by a whip left; 8px shake.
- **Transitions.** cut, whip, push, cut; a flash at the turn.
- **Never.** Serif, rounded softness, a second colour.

## 5. Signal Dark (`signal-dark`)

- **Colours.** navy `#0B1020`, panel `#131B35`, text `#E8EEFF`, signal cyan `#3DF5FF` (brandable), electric blue
  `#3D5BFF`, alarm `#FF4D6D`. Themes: `navy`, `panel`, `signal`, `blue`.
- **Type.** Archivo 800 (wdth 88), accents in the same face; mono readouts.
- **Motion.** rise and punch, slams for the problem; words leave by a whip up; 10px shake; no confetti.
- **Transitions.** whip, cut, truchet, whip; iris at the turn; truchet into the product.
- **Never.** Warm colours, serif, decoration that pretends to be data.

## 6. Brand (`brand`)

Built from `brand.colors` in `scenes.json` (take them from `brand.json`, check them against the screenshots):
`bg` (the site's main background), `ink` (its text), `accent` (its action colour), `alarm` (a red, or leave it out).
Themes: `base` (the site's background), `dark`, `paper`, `accent`. The motion signature is borrowed:
`"brandMotion": "mono-swiss"` (or any look key); by default a light site borrows Cream Editorial's calm motion and a
dark one Neon Night's springs. With `"font": { "display": "Anton" }` (after `node tools/fetch-font.mjs "Anton"`) the
headlines and the lockup name are set in the brand's own face.

## Adding a look

Copy a block in `LOOKS` (build.mjs) and change it:

- `themes`: one token set per background (`bg fg fg2 acc onacc alarm`).
- `roles`: which theme each scene role sits on (`hook problem answer title screen stat versus cta lockup race morph
  burst word wall`), `world` (the colour-world colours for screens) and `cycle` (the rest, in turn).
- `cuts`: four beat-cut panels as `[theme, "fg" | "acc" | "alarm", entry, wdth]`, entries from slam, accel, rise, decel.
- `type`: `font` (`vf` = Archivo, `serif`), `wdth`, `wght`, `ls`, `upper`, `accent` (`serif`, `vf`, `same`), `kin`.
- `motion`: `in`, `problem`, `emph`, `alarm` (entry physics), `exit`, `exitDir`, `shake` (px), `fringe`, `confetti`.
- `tx`: `cycle` (the default transitions in turn), `turn`, `section`, `list`, `end`.

Build the example brief in it, read the `contrast:` line, render a draft and read the sheets.
