# Character library

<!-- characters:count -->
35 characters: 20 people, 10 four-legged animals, 5 other animals.
<!-- /characters:count -->

Every character that CharAI draws is here to reuse. People are skins in `skins/`; animals are puppets in `extras/puppets/`. All of them are free to use and change under the Apache License 2.0, and you can still draw your own ([CHARACTER.md](CHARACTER.md)). The same list, with the pictures and two copy buttons per character (the script line, and a ready prompt for your AI agent), is on [`gallery/characters.html`](../gallery/characters.html).

## How to use one

Write the character's name in the cast line of a film. No copying, no folder: any film in this repository finds it.

```
actor Baker = skin baker at 500
puppet Rex = dog at 300
```

Then check and look: `node tools/check.cjs films/x`, `node tools/sheet.cjs films/x sheet.png`. A film's own `skins/` or `puppets/` folder is looked at first, so a copy there with the same name wins. Animals start in their own first state (`stand`, `perch`, `rest`, `sit`; the bear starts lurking in the dark, so give it `stand`). The states each animal has are in the tables below; their arguments are in [ANIMALS.md](ANIMALS.md), [ANIMALS-OTHER.md](ANIMALS-OTHER.md) and [ANIMALS-MORE.md](ANIMALS-MORE.md).

## How to customise one

The quickest way is the page: press "Copy prompt to customise" on a card, paste it to your agent, and say what you want changed. The prompt holds the character's whole file and the instructions. To do it yourself, here are six recipes. Each file below was run through the checker and looked at.

### People: three recipes

A person is changed by a new skin that `extends` the character: it takes everything of the original and only the fields you write change. Make it in your film's folder (`films/<film>/skins/<name>.js`; the file name, `name` and key are the same word), then:

```
node tools/skincheck.cjs films/<film>/skins/<name>.js     # must print OK: 0 errors
node tools/cast.cjs films/<film>/skins/<name>.js out.png  # six poses: look at them
```

**1. Recolour: change `palette`.** Kai in other colours. The palette names are the ones in `skins/kai.js` (shades are written out when the skin has them).

```js
// skins/ember.js - Kai in other colours: green tunic, ginger hair, darker skin, blue scarf.
(function (g) {
  (g.CharSkins = g.CharSkins || {}).ember = { name: 'ember', extends: 'kai',
    palette: {
      skin: '#a8704a', skinShade: '#8a5636',
      hair: '#8a3a1e', hairShade: '#5e2612', hairLight: '#b85a34',
      top: '#2f8f5b', topShade: '#216b43', trim: '#f4d35e',
      accent: '#2a6fb5', accentShade: '#1f5388', stripe: '#4a90d4' } };
})(typeof self !== 'undefined' ? self : this);
```

**2. Change the body: `build` numbers (and `motion`).** The baker as a tall, thin man. This works for every skin that extends `mannequin` (all of them except `tess`, `kai` and `ren`, which draw their own body and use `proportions`). `heads` is the height in heads; the numbers are in [CHARACTER.md](CHARACTER.md) "Choosing numbers". His apron and hat are the baker's, fitted to the new body.

```js
// skins/lank.js - the baker as a tall, thin man: same hat, apron and moustache on a new body.
(function (g) {
  (g.CharSkins = g.CharSkins || {}).lank = { name: 'lank', extends: 'baker',
    build:  { heads: 7.4, belly: 0.02, chest: 0.72, waist: 0.55, hips: 0.78, arm: 0.1, leg: 0.17 },
    motion: { weight: 0.1, energy: 0.6, posture: 0.2 } };
})(typeof self !== 'undefined' ? self : this);
```

**3. Add or swap a garment or hair: `parts` and `chains`.** Nora with a bob, a beanie and a long coat. A part you write replaces the original's part of that name (`hair`, `torso`, `arm`, `leg`, `skirt`); `null` removes one, here the ponytail chain. Garments are covers that fit any body ([CHARACTER.md](CHARACTER.md) "Clothes").

```js
// skins/mina.js - Nora with a bob, a beanie and a long plum coat instead of the ponytail and T-shirt.
(function (g) {
  (g.CharSkins = g.CharSkins || {}).mina = { name: 'mina', extends: 'nora',
    palette: { coat: '#7a3b5e', hat: '#e0b84a', hair: '#3a2a22' },
    parts: {
      hair: [
        { d: 'M-0.52 0.55C-0.6 1.05 0.1 1.2 0.44 0.82C0.2 0.92 -0.05 0.9 -0.1 0.4C-0.3 0.2 -0.5 0.3 -0.52 0.55Z', fill: 'hair' },
        { d: 'M-0.5 0.88C-0.45 1.3 0.45 1.3 0.5 0.88C0.2 0.96 -0.2 0.96 -0.5 0.88Z', fill: 'hat' } ],
      torso: [{ cover: true, loose: 0.02, fill: 'shirt' }, { cover: [0, 1.05], loose: 0.04, fill: 'coat' }],
      arm: { cover: [0, 0.95], loose: 0.03, fill: 'coat' },
      skirt: { skirt: true, length: 0.55, flare: 0.12, fill: 'coat', hem: { fill: 'hat', w: 0.04 } } },
    chains: { tail: null } };
})(typeof self !== 'undefined' ? self : this);
```

### Animals: three recipes

A puppet cannot `extends` another, because its head is code. Copy the file to your film's folder (`films/<film>/puppets/<name>.js`), give it a new name in two places (`name:` and the last line), and change only the one thing the recipe is about. Each file below is the complete puppet, so you can paste it as it stands. Use it with `puppet Rusty = ginger at 300`, then:

```
node tools/check.cjs films/<film>                    # must print OK: 0 errors
node tools/sheet.cjs films/<film> sheet.png --n=6    # look at the frames
```

**1. Colours: the palette.** The cat as a ginger tabby: the coat, its shadow tone (`coatDark`), the stripes, the eyes and the tail tip. Every colour has a darker twin for the far side, so change both.

```js
// puppets/ginger.js - the cat in a ginger tabby coat with green eyes: only the palette changed.
//   puppet Rusty = ginger at 300
(function (g) {
  'use strict';
  const Q = g.CharQuad;
  if (!Q) return;   // needs src/quad.js loaded first
  const C = { coat: '#dd8a32', coatDark: '#b0641c', stripe: '#a85a16', white: '#f2eee6', whiteDark: '#cdc8bd',
    nose: '#d98a93', eye: '#7ab648', pupil: '#1c1d1a', inner: '#d9a3a6', mouth: '#7a3036', whisker: '#f7f4ee',
    paw: '#f2eee6', pawDark: '#cdc8bd', tailTip: '#a85a16' };

  function head(p, B, C, k) {
    const s = B.head, r = k.r1;
    let o = '';
    // far ear first (behind the skull), then the skull
    o += k.ear('prick', [0.08 * s, -0.36 * s], 0.5 * s, -14 - p.earFar * 0.8, C.coatDark);
    const ja = 26 * p.jaw, hinge = [0.32 * s, 0.14 * s];
    o += `<g transform="rotate(${r(ja)} ${r(hinge[0])} ${r(hinge[1])})">` +
      (p.jaw > 0.05 ? `<path d="M${r(0.36 * s)} ${r(0.1 * s)}L${r(0.82 * s)} ${r(0.1 * s)}L${r(0.74 * s)} ${r(0.2 * s)}L${r(0.4 * s)} ${r(0.22 * s)}Z" fill="${C.mouth}"/>` : '') +
      `<path d="M${r(0.3 * s)} ${r(0.12 * s)}C${r(0.5 * s)} ${r(0.18 * s)} ${r(0.66 * s)} ${r(0.16 * s)} ${r(0.76 * s)} ${r(0.16 * s)}C${r(0.72 * s)} ${r(0.26 * s)} ${r(0.5 * s)} ${r(0.3 * s)} ${r(0.34 * s)} ${r(0.26 * s)}Z" fill="${C.white}"/></g>`;
    o += k.blob([[-0.08 * s, 0.02 * s], [0.02 * s, -0.3 * s], [0.34 * s, -0.42 * s], [0.62 * s, -0.3 * s], [0.8 * s, -0.08 * s],
      [0.84 * s, 0.06 * s], [0.66 * s, 0.17 * s], [0.3 * s, 0.24 * s], [0.04 * s, 0.2 * s]], C.coat);
    // tabby stripes on the forehead, white muzzle and cheek
    o += `<path d="M${r(0.3 * s)} ${r(-0.4 * s)}L${r(0.34 * s)} ${r(-0.27 * s)}M${r(0.42 * s)} ${r(-0.39 * s)}L${r(0.44 * s)} ${r(-0.27 * s)}M${r(0.2 * s)} ${r(-0.36 * s)}L${r(0.25 * s)} ${r(-0.25 * s)}M${r(0.06 * s)} ${r(-0.05 * s)}L${r(0.2 * s)} ${r(-0.02 * s)}M${r(0.08 * s)} ${r(0.06 * s)}L${r(0.2 * s)} ${r(0.05 * s)}" stroke="${C.stripe}" stroke-width="${r(0.045 * s)}" stroke-linecap="round" fill="none"/>`;
    o += k.blob([[0.6 * s, -0.12 * s], [0.84 * s, -0.04 * s], [0.84 * s, 0.07 * s], [0.68 * s, 0.17 * s], [0.48 * s, 0.14 * s], [0.5 * s, 0.0]], C.white);
    o += `<path d="M${r(0.8 * s)} ${r(-0.07 * s)}L${r(0.87 * s)} ${r(-0.05 * s)}L${r(0.82 * s)} ${r(0.02 * s)}Z" fill="${C.nose}"/>`;
    // eye: almond, green, slit pupil; shut = a curve
    const ex = 0.55 * s, ey = -0.17 * s, shut = Math.max(p.blink, p.squint || 0);
    if (shut > 0.5) o += `<path d="M${r(ex - 0.08 * s)} ${r(ey)}Q${r(ex)} ${r(ey + 0.05 * s)} ${r(ex + 0.08 * s)} ${r(ey - 0.01 * s)}" stroke="${C.pupil}" stroke-width="${r(0.03 * s)}" fill="none" stroke-linecap="round"/>`;
    else o += `<path d="M${r(ex - 0.09 * s)} ${r(ey)}Q${r(ex)} ${r(ey - 0.1 * s)} ${r(ex + 0.09 * s)} ${r(ey - 0.02 * s)}Q${r(ex)} ${r(ey + 0.08 * s)} ${r(ex - 0.09 * s)} ${r(ey)}Z" fill="${C.eye}"/>` +
      `<ellipse cx="${r(ex + 0.01 * s)}" cy="${r(ey - 0.01 * s + (p.eye || 0) * -0.02 * s)}" rx="${r(0.018 * s)}" ry="${r(0.05 * s)}" fill="${C.pupil}"/>`;
    // whiskers
    o += `<path d="M${r(0.72 * s)} ${r(0.06 * s)}L${r(1.12 * s)} ${r(-0.02 * s)}M${r(0.72 * s)} ${r(0.08 * s)}L${r(1.1 * s)} ${r(0.12 * s)}M${r(0.7 * s)} ${r(0.1 * s)}L${r(1.02 * s)} ${r(0.22 * s)}" stroke="${C.whisker}" stroke-width="${r(0.018 * s)}" stroke-linecap="round" opacity="0.9"/>`;
    // near ear
    o += k.ear('prick', [0.26 * s, -0.38 * s], 0.52 * s, -6 - p.ear * 0.8, C.coat, C.inner);
    return o;
  }
  function marks(p, B, C, k) {   // white bib and tabby stripes over the back
    let o = k.blob([k.at(1, 0.42, 0.05), k.at(1, 0.36, -0.3), k.at(1, 0.05, -0.48), k.at(0.88, 0, -0.42), k.at(0.94, 0.08, -0.05)], C.white);
    for (const s of [0.12, 0.3, 0.48, 0.66]) {
      const a = k.at(s, 0, 0.47), b = k.at(s - 0.04, 0, 0.12), m = k.at(s + 0.03, 0, 0.3);
      o += `<path d="M${k.P2(a)}Q${k.P2(m)} ${k.P2(b)}" stroke="${C.stripe}" stroke-width="${k.r1(0.1 * B.chest)}" stroke-linecap="round" fill="none"/>`;
    }
    return o;
  }

  const cat = Q.make({
    name: 'ginger', seed: 7, voice: 'meow', curl: true, wag: false, tailRun: 4,
    body: { length: 72, chest: 31, leg: 33, head: 32, neck: 16, tail: 68, ear: 'prick', tuck: 0.35, thick: 1.15, paw: 1,
      tailWidth: [0.34, 0.24], tailCarry: 40, neckAngle: 38, headAngle: -6, gallop: false, trotAt: 5.2, ramp: 0.4, hunter: true },
    palette: C, head, marks,
  });
  (g.CharPuppets = g.CharPuppets || {}).ginger = cat;
})(typeof globalThis !== 'undefined' ? globalThis : this);
```

**2. Body: the `body` numbers.** The dog on a long, low body (a basset): `length` 140, `leg` 26, bigger paws, a lower belly (`tuck`), a lower tail and a lower head carriage. The meaning of every number is in the table in [ANIMALS.md](ANIMALS.md).

```js
// puppets/basset.js - the dog on a long, low body: only the body numbers changed.
//   puppet Bo = basset at 300
(function (g) {
  'use strict';
  const Q = g.CharQuad;
  if (!Q) return;   // needs src/quad.js loaded first
  const C = { coat: '#c8894a', coatDark: '#9c6532', white: '#f4ead9', whiteDark: '#d3c3aa', ear: '#6e4327', earDark: '#4e2d18',
    nose: '#2a1d17', eye: '#211712', mouth: '#7a2b2b', tongue: '#e37b84', collar: '#2f8a92', tag: '#e8b84a',
    paw: '#f4ead9', pawDark: '#d3c3aa', tailTip: '#f4ead9' };

  function head(p, B, C, k) {
    const s = B.head, r = k.r1;
    const ja = 30 * p.jaw;                        // lower jaw drop, degrees
    let o = '';
    // lower jaw hinged under the eye
    const hinge = [0.42 * s, 0.12 * s];
    o += `<g transform="rotate(${r(ja)} ${r(hinge[0])} ${r(hinge[1])})">` +
      (p.jaw > 0.05 ? `<path d="M${r(0.42 * s)} ${r(0.05 * s)}L${r(0.98 * s)} ${r(0.05 * s)}L${r(0.92 * s)} ${r(0.16 * s)}L${r(0.45 * s)} ${r(0.2 * s)}Z" fill="${C.mouth}"/>` : '') +
      (p.tongue > 0.05 ? `<path d="M${r(0.6 * s)} ${r(0.13 * s)}C${r(0.8 * s)} ${r(0.12 * s)} ${r(0.92 * s)} ${r((0.2 + 0.25 * p.tongue) * s)} ${r(0.82 * s)} ${r((0.26 + 0.25 * p.tongue) * s)}C${r(0.72 * s)} ${r((0.3 + 0.2 * p.tongue) * s)} ${r(0.62 * s)} ${r(0.22 * s)} ${r(0.6 * s)} ${r(0.13 * s)}Z" fill="${C.tongue}"/>` : '') +
      `<path d="M${r(0.36 * s)} ${r(0.08 * s)}C${r(0.6 * s)} ${r(0.14 * s)} ${r(0.82 * s)} ${r(0.12 * s)} ${r(0.92 * s)} ${r(0.12 * s)}C${r(0.92 * s)} ${r(0.2 * s)} ${r(0.7 * s)} ${r(0.26 * s)} ${r(0.42 * s)} ${r(0.24 * s)}Z" fill="${C.white}"/></g>`;
    // skull and muzzle
    o += k.blob([[-0.12 * s, -0.05 * s], [0.08 * s, -0.36 * s], [0.42 * s, -0.4 * s], [0.62 * s, -0.24 * s], [0.98 * s, -0.16 * s],
      [1.04 * s, 0.0], [0.9 * s, 0.1 * s], [0.45 * s, 0.14 * s], [0.08 * s, 0.22 * s]], C.coat);
    // white blaze down the face and the muzzle
    o += k.blob([[0.5 * s, -0.36 * s], [0.62 * s, -0.22 * s], [0.98 * s, -0.15 * s], [1.03 * s, 0.0], [0.9 * s, 0.1 * s], [0.6 * s, 0.1 * s], [0.52 * s, -0.12 * s]], C.white);
    // nose
    o += k.ell([0.99 * s, -0.1 * s], 0.085 * s, 0.07 * s, -10, C.nose);
    // eye: a soft dark eye with a light; closes as a line
    const ex = 0.46 * s, ey = -0.2 * s;
    const shut = Math.max(p.blink, p.squint || 0);
    if (shut > 0.5) o += `<path d="M${r(ex - 0.06 * s)} ${r(ey + 0.01 * s)}Q${r(ex)} ${r(ey + 0.05 * s)} ${r(ex + 0.06 * s)} ${r(ey + 0.01 * s)}" stroke="${C.eye}" stroke-width="${r(0.03 * s)}" fill="none" stroke-linecap="round"/>`;
    else o += `<circle cx="${r(ex)}" cy="${r(ey + (p.eye || 0) * -0.02 * s)}" r="${r(0.055 * s)}" fill="${C.eye}"/><circle cx="${r(ex + 0.02 * s)}" cy="${r(ey - 0.025 * s)}" r="${r(0.018 * s)}" fill="#fff"/>` +
      `<path d="M${r(ex - 0.08 * s)} ${r(ey - 0.09 * s)}Q${r(ex)} ${r(ey - 0.13 * s)} ${r(ex + 0.07 * s)} ${r(ey - 0.08 * s)}" stroke="${C.coatDark}" stroke-width="${r(0.03 * s)}" fill="none" stroke-linecap="round"/>`;
    // near ear: a folded flap that swings on its spring
    o += k.ear('drop', [0.1 * s, -0.3 * s], 0.5 * s, -18 - p.ear * 0.9, C.ear);
    return o;
  }
  // far ear, drawn behind the head in the darker tone
  const headFar = (p, B, C, k) => k.ear('drop', [0.16 * B.head, -0.34 * B.head], 0.46 * B.head, -40 - p.earFar * 0.9, C.earDark);
  function marks(p, B, C, k) {   // white chest blaze
    return k.blob([k.at(1, 0.4, 0.12), k.at(1, 0.36, -0.28), k.at(1, 0.05, -0.48), k.at(0.86, 0, -0.44), k.at(0.92, 0.05, -0.05)], C.white);
  }
  function collar(p, B, C, k, N0, N1) {
    const q = [k.lerp(N0[0], N1[0], 0.55), k.lerp(N0[1], N1[1], 0.55)], d = [N1[0] - N0[0], N1[1] - N0[1]], l = Math.hypot(d[0], d[1]) || 1;
    const nx = -d[1] / l, ny = d[0] / l, w = 0.3 * B.chest;
    const a = [q[0] + nx * w, q[1] + ny * w], b = [q[0] - nx * w, q[1] - ny * w];
    return k.limb(a, b, 0.11 * B.chest, 0.11 * B.chest, C.collar) + `<circle cx="${k.r1(a[0] + 2)}" cy="${k.r1(a[1] + 0.09 * B.chest)}" r="${k.r1(0.07 * B.chest)}" fill="${C.tag}"/>`;
  }

  const dog = Q.make({
    name: 'basset', seed: 3, voice: 'bark', pant: true,
    body: { length: 140, chest: 44, leg: 26, head: 46, neck: 34, tail: 48, ear: 'drop', tuck: 0.2, thick: 1.15, paw: 1.3,
      tailWidth: [0.26, 0.1], tailCarry: 30, neckAngle: 38, headAngle: -16, gallop: true, trotAt: 4.6, gallopAt: 11 },
    palette: C, head, headFar, marks, collar,
  });
  (g.CharPuppets = g.CharPuppets || {}).basset = dog;
})(typeof globalThis !== 'undefined' ? globalThis : this);
```

**3. Markings: `pattern`.** The dog as a dalmatian: a white coat and black ears in the palette, and `pattern: { type: 'spots', n: 22, size: 0.06 }` in the body, which places the spots once and carries them with the spine. `'stripes'` and `'rosettes'` work the same way (the table "Parts and patterns" in [ANIMALS.md](ANIMALS.md)); the spot colour is `stripe`.

```js
// puppets/dalmatian.js - the dog with a white coat, black ears and a spotted body: palette plus a spots pattern.
//   puppet Dot = dalmatian at 300
(function (g) {
  'use strict';
  const Q = g.CharQuad;
  if (!Q) return;   // needs src/quad.js loaded first
  const C = { coat: '#f3efe6', coatDark: '#cfc8ba', white: '#fffdf8', whiteDark: '#d9d3c6', ear: '#2b2521', earDark: '#1b1714', stripe: '#2b2521',
    nose: '#2a1d17', eye: '#211712', mouth: '#7a2b2b', tongue: '#e37b84', collar: '#2f8a92', tag: '#e8b84a',
    paw: '#f3efe6', pawDark: '#cfc8ba', tailTip: '#f3efe6' };

  function head(p, B, C, k) {
    const s = B.head, r = k.r1;
    const ja = 30 * p.jaw;                        // lower jaw drop, degrees
    let o = '';
    // lower jaw hinged under the eye
    const hinge = [0.42 * s, 0.12 * s];
    o += `<g transform="rotate(${r(ja)} ${r(hinge[0])} ${r(hinge[1])})">` +
      (p.jaw > 0.05 ? `<path d="M${r(0.42 * s)} ${r(0.05 * s)}L${r(0.98 * s)} ${r(0.05 * s)}L${r(0.92 * s)} ${r(0.16 * s)}L${r(0.45 * s)} ${r(0.2 * s)}Z" fill="${C.mouth}"/>` : '') +
      (p.tongue > 0.05 ? `<path d="M${r(0.6 * s)} ${r(0.13 * s)}C${r(0.8 * s)} ${r(0.12 * s)} ${r(0.92 * s)} ${r((0.2 + 0.25 * p.tongue) * s)} ${r(0.82 * s)} ${r((0.26 + 0.25 * p.tongue) * s)}C${r(0.72 * s)} ${r((0.3 + 0.2 * p.tongue) * s)} ${r(0.62 * s)} ${r(0.22 * s)} ${r(0.6 * s)} ${r(0.13 * s)}Z" fill="${C.tongue}"/>` : '') +
      `<path d="M${r(0.36 * s)} ${r(0.08 * s)}C${r(0.6 * s)} ${r(0.14 * s)} ${r(0.82 * s)} ${r(0.12 * s)} ${r(0.92 * s)} ${r(0.12 * s)}C${r(0.92 * s)} ${r(0.2 * s)} ${r(0.7 * s)} ${r(0.26 * s)} ${r(0.42 * s)} ${r(0.24 * s)}Z" fill="${C.white}"/></g>`;
    // skull and muzzle
    o += k.blob([[-0.12 * s, -0.05 * s], [0.08 * s, -0.36 * s], [0.42 * s, -0.4 * s], [0.62 * s, -0.24 * s], [0.98 * s, -0.16 * s],
      [1.04 * s, 0.0], [0.9 * s, 0.1 * s], [0.45 * s, 0.14 * s], [0.08 * s, 0.22 * s]], C.coat);
    // white blaze down the face and the muzzle
    o += k.blob([[0.5 * s, -0.36 * s], [0.62 * s, -0.22 * s], [0.98 * s, -0.15 * s], [1.03 * s, 0.0], [0.9 * s, 0.1 * s], [0.6 * s, 0.1 * s], [0.52 * s, -0.12 * s]], C.white);
    // nose
    o += k.ell([0.99 * s, -0.1 * s], 0.085 * s, 0.07 * s, -10, C.nose);
    // eye: a soft dark eye with a light; closes as a line
    const ex = 0.46 * s, ey = -0.2 * s;
    const shut = Math.max(p.blink, p.squint || 0);
    if (shut > 0.5) o += `<path d="M${r(ex - 0.06 * s)} ${r(ey + 0.01 * s)}Q${r(ex)} ${r(ey + 0.05 * s)} ${r(ex + 0.06 * s)} ${r(ey + 0.01 * s)}" stroke="${C.eye}" stroke-width="${r(0.03 * s)}" fill="none" stroke-linecap="round"/>`;
    else o += `<circle cx="${r(ex)}" cy="${r(ey + (p.eye || 0) * -0.02 * s)}" r="${r(0.055 * s)}" fill="${C.eye}"/><circle cx="${r(ex + 0.02 * s)}" cy="${r(ey - 0.025 * s)}" r="${r(0.018 * s)}" fill="#fff"/>` +
      `<path d="M${r(ex - 0.08 * s)} ${r(ey - 0.09 * s)}Q${r(ex)} ${r(ey - 0.13 * s)} ${r(ex + 0.07 * s)} ${r(ey - 0.08 * s)}" stroke="${C.coatDark}" stroke-width="${r(0.03 * s)}" fill="none" stroke-linecap="round"/>`;
    // near ear: a folded flap that swings on its spring
    o += k.ear('drop', [0.1 * s, -0.3 * s], 0.5 * s, -18 - p.ear * 0.9, C.ear);
    return o;
  }
  // far ear, drawn behind the head in the darker tone
  const headFar = (p, B, C, k) => k.ear('drop', [0.16 * B.head, -0.34 * B.head], 0.46 * B.head, -40 - p.earFar * 0.9, C.earDark);
  function marks(p, B, C, k) {   // white chest blaze
    return k.blob([k.at(1, 0.4, 0.12), k.at(1, 0.36, -0.28), k.at(1, 0.05, -0.48), k.at(0.86, 0, -0.44), k.at(0.92, 0.05, -0.05)], C.white);
  }
  function collar(p, B, C, k, N0, N1) {
    const q = [k.lerp(N0[0], N1[0], 0.55), k.lerp(N0[1], N1[1], 0.55)], d = [N1[0] - N0[0], N1[1] - N0[1]], l = Math.hypot(d[0], d[1]) || 1;
    const nx = -d[1] / l, ny = d[0] / l, w = 0.3 * B.chest;
    const a = [q[0] + nx * w, q[1] + ny * w], b = [q[0] - nx * w, q[1] - ny * w];
    return k.limb(a, b, 0.11 * B.chest, 0.11 * B.chest, C.collar) + `<circle cx="${k.r1(a[0] + 2)}" cy="${k.r1(a[1] + 0.09 * B.chest)}" r="${k.r1(0.07 * B.chest)}" fill="${C.tag}"/>`;
  }

  const dog = Q.make({
    name: 'dalmatian', seed: 3, voice: 'bark', pant: true,
    body: { length: 112, chest: 46, leg: 64, head: 42, neck: 44, tail: 56, ear: 'drop', tuck: 0.6, thick: 1, paw: 1,
      tailWidth: [0.26, 0.1], tailCarry: 18, neckAngle: 50, headAngle: -10, gallop: true, trotAt: 4.6, gallopAt: 11,
      pattern: { type: 'spots', n: 22, size: 0.06 } },
    palette: C, head, headFar, marks, collar,
  });
  (g.CharPuppets = g.CharPuppets || {}).dalmatian = dog;
})(typeof globalThis !== 'undefined' ? globalThis : this);
```

## People

<!-- characters:people -->
| Picture | Name | What it is | File | KB | Speaking |
| --- | --- | --- | --- | ---: | --- |
| <a href="../skins/mannequin.js"><img src="img/characters/mannequin.png" width="260" alt="mannequin"></a> | <a id="mannequin"></a>**mannequin** | The plain base body: a grey-blue adult in a plain suit. Every number-only person is this body with other numbers. | [`skins/mannequin.js`](../skins/mannequin.js) | 1.0 | yes |
| <a href="../skins/tess.js"><img src="img/characters/tess.png" width="260" alt="tess"></a> | <a id="tess"></a>**tess** | A small girl (3 heads tall) with chestnut pigtails, a yellow tunic, a red scarf and red trainers; thin ink outline. | [`skins/tess.js`](../skins/tess.js) | 16.8 | yes |
| <a href="../skins/kai.js"><img src="img/characters/kai.png" width="260" alt="kai"></a> | <a id="kai"></a>**kai** | A ten-year-old boy (3 heads) with messy dark hair, a red knitted scarf, a blue tunic and a wooden sword on his back. | [`skins/kai.js`](../skins/kai.js) | 17.1 | yes |
| <a href="../skins/ren.js"><img src="img/characters/ren.png" width="260" alt="ren"></a> | <a id="ren"></a>**ren** | A small girl (3 heads) with black hair in a high bunch, a blue pinafore and a yellow scarf: tess recoloured. | [`skins/ren.js`](../skins/ren.js) | 0.8 | yes |
| <a href="../skins/tot.js"><img src="img/characters/tot.png" width="260" alt="tot"></a> | <a id="tot"></a>**tot** | A toddler (2.3 heads) with a wisp of blond hair and a yellow romper. | [`skins/tot.js`](../skins/tot.js) | 1.7 | no |
| <a href="../skins/toddler.js"><img src="img/characters/toddler.png" width="260" alt="toddler"></a> | <a id="toddler"></a>**toddler** | A toddler (2.3 heads) with short fair hair in an ochre top: numbers only. | [`skins/toddler.js`](../skins/toddler.js) | 0.4 | yes |
| <a href="../skins/teen.js"><img src="img/characters/teen.png" width="260" alt="teen"></a> | <a id="teen"></a>**teen** | A teenager (6.2 heads) with short dark hair in a green tunic: numbers only. | [`skins/teen.js`](../skins/teen.js) | 0.4 | yes |
| <a href="../skins/nora.js"><img src="img/characters/nora.png" width="260" alt="nora"></a> | <a id="nora"></a>**nora** | A woman (7 heads) in a red T-shirt, jeans and boots, with a swinging ponytail. | [`skins/nora.js`](../skins/nora.js) | 0.9 | yes |
| <a href="../skins/skye.js"><img src="img/characters/skye.png" width="260" alt="skye"></a> | <a id="skye"></a>**skye** | A teenage girl with teal hair, a grey hoodie, black jeans, white trainers, a purple backpack and headphones. | [`skins/skye.js`](../skins/skye.js) | 4.9 | yes |
| <a href="../skins/vera.js"><img src="img/characters/vera.png" width="260" alt="vera"></a> | <a id="vera"></a>**vera** | A tall woman with dark skin and her hair in a bun, in a long green dress with a gold hem. | [`skins/vera.js`](../skins/vera.js) | 1.3 | yes |
| <a href="../skins/tallwoman.js"><img src="img/characters/tallwoman.png" width="260" alt="tallwoman"></a> | <a id="tallwoman"></a>**tallwoman** | A tall thin woman (7.6 heads) with auburn hair in a long purple dress: numbers and one garment. | [`skins/tallwoman.js`](../skins/tallwoman.js) | 0.7 | yes |
| <a href="../skins/athlete.js"><img src="img/characters/athlete.png" width="260" alt="athlete"></a> | <a id="athlete"></a>**athlete** | A tall, muscular athlete (7.6 heads) with dark skin, a red vest and short shorts: numbers only. | [`skins/athlete.js`](../skins/athlete.js) | 0.4 | yes |
| <a href="../skins/titan.js"><img src="img/characters/titan.png" width="260" alt="titan"></a> | <a id="titan"></a>**titan** | A basketball player in a red number 7 vest, black shorts, a white headband and white socks. | [`skins/titan.js`](../skins/titan.js) | 1.6 | no |
| <a href="../skins/baker.js"><img src="img/characters/baker.png" width="260" alt="baker"></a> | <a id="baker"></a>**baker** | A heavy baker with a moustache, a tall white hat, a white tunic, a cream apron and checked trousers; speaks with an open-and-closed mouth. | [`skins/baker.js`](../skins/baker.js) | 2.9 | yes |
| <a href="../skins/bigman.js"><img src="img/characters/bigman.png" width="260" alt="bigman"></a> | <a id="bigman"></a>**bigman** | A fat man (5.6 heads) in a blue smock with short brown hair: numbers only. | [`skins/bigman.js`](../skins/bigman.js) | 0.5 | yes |
| <a href="../skins/captain.js"><img src="img/characters/captain.png" width="260" alt="captain"></a> | <a id="captain"></a>**captain** | An old sea captain with a white beard, a navy coat with gold buttons, a peaked cap and a walking stick. | [`skins/captain.js`](../skins/captain.js) | 2.1 | yes |
| <a href="../skins/duchess.js"><img src="img/characters/duchess.png" width="260" alt="duchess"></a> | <a id="duchess"></a>**duchess** | A tall old lady with a grey bun in a long plum dress and a wide lilac hat. | [`skins/duchess.js`](../skins/duchess.js) | 1.9 | yes |
| <a href="../skins/gramps.js"><img src="img/characters/gramps.png" width="260" alt="gramps"></a> | <a id="gramps"></a>**gramps** | A stooped old man, bald with a white fringe, glasses and a brown jacket with a fleece collar. | [`skins/gramps.js`](../skins/gramps.js) | 2.1 | no |
| <a href="../skins/gran.js"><img src="img/characters/gran.png" width="260" alt="gran"></a> | <a id="gran"></a>**gran** | An old woman in a lilac dress and a dark beret, with round glasses, earrings and a walking stick. | [`skins/gran.js`](../skins/gran.js) | 1.5 | yes |
| <a href="../skins/oldman.js"><img src="img/characters/oldman.png" width="260" alt="oldman"></a> | <a id="oldman"></a>**oldman** | A stooped old man (6.6 heads) with white hair in an olive smock: numbers only. | [`skins/oldman.js`](../skins/oldman.js) | 0.4 | yes |
<!-- /characters:people -->

Speaking: "yes" means the mouth moves with speech (a generated mouth, or drawn mouth shapes); "no" means the head is drawn without mouth shapes, so the mouth will not move well. Add `swaps.mouth` ([SPEECH.md](SPEECH.md)) to fix that in your own copy. Most people are `extends: 'mannequin'` skins, so the body is numbers.

## Four-legged animals

<!-- characters:four -->
| Picture | Name | What it is | File | KB | States |
| --- | --- | --- | --- | ---: | --- |
| <a href="../extras/puppets/dog.js"><img src="img/characters/dog.png" width="260" alt="dog"></a> | <a id="dog"></a>**dog** | A medium tan dog with a white blaze and socks, folded dark ears and a teal collar. | [`extras/puppets/dog.js`](../extras/puppets/dog.js) | 4.8 | stand walk trot gallop chase flee sit lie getup sniff look bark shake startle wag stretch |
| <a href="../extras/puppets/cat.js"><img src="img/characters/cat.png" width="260" alt="cat"></a> | <a id="cat"></a>**cat** | A grey tabby with white socks and bib, green eyes and a long ringed tail. | [`extras/puppets/cat.js`](../extras/puppets/cat.js) | 4.7 | stand walk trot chase flee stalk crouch pounce sit lie getup sniff look meow shake startle stretch |
| <a href="../extras/puppets/tiger.js"><img src="img/characters/tiger.png" width="260" alt="tiger"></a> | <a id="tiger"></a>**tiger** | A heavy striped big cat: burnt-orange coat, white cheek ruff, amber eyes and a black-tipped ringed tail. | [`extras/puppets/tiger.js`](../extras/puppets/tiger.js) | 5.1 | stand walk trot gallop chase flee stalk crouch pounce sit lie getup sniff look roar shake startle stretch |
| <a href="../extras/puppets/lion.js"><img src="img/characters/lion.png" width="260" alt="lion"></a> | <a id="lion"></a>**lion** | A male lion with a tawny coat, a big dark-brown mane and a dark tail tuft. | [`extras/puppets/lion.js`](../extras/puppets/lion.js) | 4.3 | stand walk trot gallop chase flee stalk crouch pounce sit lie getup sniff look roar shake startle wag stretch |
| <a href="../extras/puppets/deer.js"><img src="img/characters/deer.png" width="260" alt="deer"></a> | <a id="deer"></a>**deer** | A white-tailed buck with a warm brown coat, big leaf ears and four-point antlers; the tail flags white when it bolts. | [`extras/puppets/deer.js`](../extras/puppets/deer.js) | 4.0 | stand walk trot gallop bound stot chase flee lie getup sniff look shake startle graze |
| <a href="../extras/puppets/zebra.js"><img src="img/characters/zebra.png" width="260" alt="zebra"></a> | <a id="zebra"></a>**zebra** | A plains zebra: cream coat, black stripes, an upright striped mane and a tufted tail. | [`extras/puppets/zebra.js`](../extras/puppets/zebra.js) | 3.7 | stand walk trot gallop chase flee lie getup sniff look shake startle graze wag |
| <a href="../extras/puppets/camel.js"><img src="img/characters/camel.png" width="260" alt="camel"></a> | <a id="camel"></a>**camel** | A one-humped dromedary with a sand coat, a long arched neck and a shaggy throat; it paces rather than trots. | [`extras/puppets/camel.js`](../extras/puppets/camel.js) | 3.7 | stand walk trot chase flee lie getup sniff look shake startle graze |
| <a href="../extras/puppets/elephant.js"><img src="img/characters/elephant.png" width="260" alt="elephant"></a> | <a id="elephant"></a>**elephant** | A savanna elephant with warm grey hide, big rose-lined ears, ivory tusks and a trunk on springs. | [`extras/puppets/elephant.js`](../extras/puppets/elephant.js) | 1.4 | stand walk charge look reach curl lift trumpet flap swing threat |
| <a href="../extras/puppets/bear.js"><img src="img/characters/bear.png" width="260" alt="bear"></a> | <a id="bear"></a>**bear** | A very large dark-brown bear with gentle eyes. It starts lurking in the dark (two glowing eyes): use stand to bring it up. | [`extras/puppets/bear.js`](../extras/puppets/bear.js) | 16.6 | stand lurk whimper relief sit rise bow nuzzle walk |
| <a href="../extras/puppets/lamb.js"><img src="img/characters/lamb.png" width="260" alt="lamb"></a> | <a id="lamb"></a>**lamb** | A small white lamb with a black face and legs and a tiny bell on a red collar (58 px tall). | [`extras/puppets/lamb.js`](../extras/puppets/lamb.js) | 8.1 | stand bleat tremble walk pronk nuzzle lie |
<!-- /characters:four -->

## Other animals

<!-- characters:other -->
| Picture | Name | What it is | File | KB | States |
| --- | --- | --- | --- | ---: | --- |
| <a href="../extras/puppets/bird.js"><img src="img/characters/bird.png" width="260" alt="bird"></a> | <a id="bird"></a>**bird** | A small songbird with a blue back and an orange breast; hops, flies and sings. | [`extras/puppets/bird.js`](../extras/puppets/bird.js) | 9.7 | perch hop flap fly peck sing flutter |
| <a href="../extras/puppets/snake.js"><img src="img/characters/snake.png" width="260" alt="snake"></a> | <a id="snake"></a>**snake** | A sand-coloured ground snake with chocolate saddles, a dark cap and a cream belly; no legs. | [`extras/puppets/snake.js`](../extras/puppets/snake.js) | 1.1 | rest slither coil rear flick strike look |
| <a href="../extras/puppets/frog.js"><img src="img/characters/frog.png" width="260" alt="frog"></a> | <a id="frog"></a>**frog** | A leaf-green pond frog with olive blotches, a dark eye mask, gold eyes and a throat that swells. | [`extras/puppets/frog.js`](../extras/puppets/frog.js) | 1.2 | sit hop leap crawl croak tongue look |
| <a href="../extras/puppets/monkey.js"><img src="img/characters/monkey.png" width="260" alt="monkey"></a> | <a id="monkey"></a>**monkey** | A chestnut monkey with a dark cap, a cream face mask, long arms and a spring-rooted tail. | [`extras/puppets/monkey.js`](../extras/puppets/monkey.js) | 3.3 | rest walk run sit stand scratch pickup hoot leap swing |
| <a href="../extras/puppets/eagle.js"><img src="img/characters/eagle.png" width="260" alt="eagle"></a> | <a id="eagle"></a>**eagle** | A sea eagle with a dark-brown body and wings, a cream head and tail, a yellow beak and feet; flies and glides. | [`extras/puppets/eagle.js`](../extras/puppets/eagle.js) | 2.5 | perch takeoff fly glide land flap |
<!-- /characters:other -->

## Where the files are, and the copies in film folders

The shared files are `skins/<name>.js` and `extras/puppets/<name>.js`. Many example films also keep their own copy of a skin in `films/<film>/skins/`, so each film still builds on its own; the shared file is the one to use and to copy from. For `baker` and `skye` the shared file is the newest version, with speaking mouths; some older films keep an earlier copy without them. Regenerate the page, these tables and the README grid after adding a character with `node tools/characters.cjs`.
