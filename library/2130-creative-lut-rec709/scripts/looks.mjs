// Look recipes. Every recipe assumes a display-referred Rec.709 / sRGB input (after CST Out).
// base = the look at 100%. Variants either scale the base (k) and add ops, or replace it (ops).

const C = (amount, pivot = 0.45, mode = 'rgb') => ({ op: 'contrast', amount, pivot, mode });
const WB = (temp, tint = 0) => ({ op: 'wb', temp, tint });
const EXP = (stops) => ({ op: 'exposure', stops });
const MATTE = (black, white = 0, soft = 0.35) => ({ op: 'matte', black, white, soft });
const SPLIT = (shHue, shSat, hiHue, hiSat, mid = null) => ({
  op: 'splitTone', sh: shSat ? { hue: shHue, sat: shSat } : null, hi: hiSat ? { hue: hiHue, sat: hiSat } : null, mid,
});
const HSL = (bands) => ({ op: 'hsl', ...bands });
const SAT = (amount, o = {}) => ({ op: 'sat', amount, ...o });
const LC = (pts) => ({ op: 'lumaCurve', pts });
const CURVE = (o) => ({ op: 'curve', ...o });
const MIX = (m) => ({ op: 'mixer', m });

const V = (name, extra = [], k = 1, pre = []) => ({ name, k, extra, pre });
const STD = (...more) => [V('Standard'), V('Soft', [], 0.6), V('Strong', [], 1.3), ...more];

export const LOOKS = [
  {
    id: '01_Kodachrome_64', short: 'Kodachrome64', title: 'Kodachrome 64',
    desc: 'Kodak reversal slide film. Dense blacks, punchy reds, rich yellows, deep blue skies, warm overall.',
    base: [
      C(0.25, 0.42),
      WB(0.15),
      HSL({
        red: { h: -3, s: 0.15, l: -0.05 }, orange: { h: -2, s: 0.05 }, yellow: { h: -6, s: 0.2, l: -0.03 },
        green: { h: -12, s: -0.1, l: -0.08 }, aqua: { h: 8, s: 0.05, l: -0.08 }, blue: { h: -8, s: 0.15, l: -0.15 },
        purple: { s: -0.15 }, magenta: { s: -0.1 },
      }),
      SPLIT(200, 0.04, 45, 0.05),
      SAT(1.08, { shadowSat: 0.1 }),
    ],
    variants: STD(
      V('Warm Sun', [WB(0.2), SPLIT(0, 0, 40, 0.04)]),
      V('Faded Slide', [MATTE(0.05, 0.03), SAT(0.9)]),
      V('Deep Blue Sky', [HSL({ blue: { s: 0.12, l: -0.12 }, aqua: { s: 0.08, l: -0.06 } })]),
    ),
  },
  {
    id: '02_Palm_Springs', short: 'PalmSprings', title: 'Palm Springs',
    desc: 'Bright, sun-drenched West Coast look. Cyan skies and pool water, warm earth tones, pop colour.',
    base: [
      EXP(0.15),
      C(0.1, 0.45),
      WB(0.2),
      SPLIT(190, 0.08, 35, 0.07),
      HSL({
        red: { h: 4 }, orange: { s: 0.1, l: 0.05 }, yellow: { h: -8, s: 0.1 }, green: { h: 15, s: -0.15 },
        aqua: { h: -5, s: 0.25 }, blue: { h: -15, s: 0.15, l: 0.05 },
      }),
      MATTE(0.03),
      SAT(1.1, { vibrance: 0.15 }),
    ],
    variants: STD(
      V('Pastel', [MATTE(0.05), SAT(0.85)], 1, [EXP(0.1)]),
      V('Golden Hour', [WB(0.3), SPLIT(0, 0, 40, 0.05)]),
      V('Pool Teal', [SPLIT(185, 0.06, 0, 0), HSL({ aqua: { s: 0.15 }, blue: { h: -10, s: 0.1 } })]),
    ),
  },
  {
    id: '03_Portra_400', short: 'Portra400', title: 'Portra 400',
    desc: 'Kodak Portra 400 negative. Gentle contrast, peach skin, pastel highlights, muted olive greens and soft blues.',
    base: [
      LC([[0, 0.03], [0.25, 0.24], [0.5, 0.52], [0.75, 0.78], [1, 0.97]]),
      WB(0.12, 0.03),
      HSL({
        red: { h: 5, s: -0.1 }, orange: { h: 2, s: -0.05, l: 0.05 }, yellow: { h: -5, s: -0.1 },
        green: { h: -15, s: -0.3 }, aqua: { s: -0.2 }, blue: { h: -8, s: -0.25, l: 0.05 }, magenta: { s: -0.2 },
      }),
      SPLIT(180, 0.03, 40, 0.04),
      SAT(0.95, { highSat: -0.25 }),
    ],
    variants: STD(
      V('Overexposed +1', [MATTE(0.04)], 1, [EXP(0.4)]),
      V('Cool Shade', [WB(-0.12)]),
      V('Golden', [WB(0.15), SPLIT(0, 0, 42, 0.05)]),
    ),
  },
  {
    id: '04_Portra_800', short: 'Portra800', title: 'Portra 800',
    desc: 'Kodak Portra 800 high-speed negative. Warmer and richer than 400, solid blacks, teal-leaning shadows.',
    base: [
      C(0.12, 0.45),
      WB(0.22, 0.02),
      SPLIT(175, 0.06, 38, 0.06),
      HSL({
        red: { s: 0.05 }, orange: { h: 3, s: 0.05 }, yellow: { h: -8 }, green: { h: -20, s: -0.2 },
        blue: { h: -10, s: -0.1 },
      }),
      MATTE(0.02),
      SAT(1.05, { shadowSat: -0.1 }),
    ],
    variants: STD(
      V('Low Light', [WB(-0.1), SAT(0.92)], 1, [EXP(0.15)]),
      V('Pushed +1', [C(0.12), SAT(1.1)]),
      V('Warm Wedding', [WB(0.12), HSL({ orange: { l: 0.05 } })]),
    ),
  },
  {
    id: '05_Fashion_Film', short: 'FashionFilm', title: 'Fashion Film',
    desc: 'Glossy editorial. Strong contrast, deep shadows, glowing skin, everything else pulled back.',
    base: [
      C(0.22, 0.45, 'luma'),
      LC([[0, 0], [0.08, 0.05], [0.5, 0.5], [1, 1]]),
      HSL({
        red: { h: 4, s: -0.05 }, orange: { s: 0.05, l: 0.08 }, yellow: { s: -0.25 }, green: { h: -10, s: -0.4 },
        aqua: { s: -0.2 }, blue: { s: -0.15, l: -0.05 }, purple: { s: -0.2 }, magenta: { s: -0.2 },
      }),
      SPLIT(210, 0.04, 30, 0.02),
      SAT(0.92),
    ],
    variants: STD(
      V('Cool Editorial', [WB(-0.15), SPLIT(215, 0.06, 0, 0)]),
      V('Warm Glow', [WB(0.15), HSL({ orange: { l: 0.05 } })]),
      V('Muted', [SAT(0.6), HSL({ orange: { s: 0.15 } })]),
    ),
  },
  {
    id: '06_Nomad', short: 'Nomad', title: 'Nomad',
    desc: 'Travel film. Earthy olive and brown tones, dusty blues, rugged contrast.',
    base: [
      C(0.15, 0.45),
      WB(0.15, -0.04),
      HSL({
        orange: { s: 0.05 }, yellow: { h: -10, s: -0.1 }, green: { h: -25, s: -0.35, l: -0.1 },
        aqua: { h: 10, s: -0.3 }, blue: { h: -10, s: -0.35 },
      }),
      SPLIT(185, 0.05, 40, 0.06),
      MATTE(0.03),
      SAT(0.9),
    ],
    variants: STD(
      V('Desert', [WB(0.2), HSL({ orange: { s: 0.1 }, red: { h: 5 } })]),
      V('Highland', [WB(-0.12), HSL({ green: { s: 0.2 } })]),
      V('Dusty Matte', [MATTE(0.05, 0.03), SAT(0.85)]),
    ),
  },
  {
    id: '07_Filmmaker', short: 'Filmmaker', title: 'Filmmaker',
    desc: 'Balanced narrative look. Gentle film contrast, soft highlight roll-off, light teal and warm split.',
    base: [
      C(0.1, 0.42),
      LC([[0, 0], [0.75, 0.76], [0.9, 0.89], [1, 0.97]]),
      SPLIT(195, 0.04, 35, 0.03),
      HSL({ green: { h: -8, s: -0.15 }, blue: { s: -0.1 } }),
      SAT(0.96, { highSat: -0.2 }),
    ],
    variants: STD(
      V('Teal Orange', [SPLIT(190, 0.06, 32, 0.05), HSL({ green: { h: 20, s: -0.1 } })]),
      V('Warm Drama', [WB(0.15), C(0.08)], 1, [EXP(-0.15)]),
      V('Neutral Clean', [SAT(1.04)], 0.5),
    ),
  },
  {
    id: '08_Portrait_160', short: 'Portrait160', title: 'Portrait 160',
    desc: 'Kodak Portra 160 style. Low contrast, true-to-life skin, highlights that never blow, quiet colour.',
    base: [
      LC([[0, 0.02], [0.25, 0.25], [0.5, 0.51], [0.8, 0.81], [1, 0.97]]),
      WB(0.05, 0.02),
      HSL({
        red: { h: 5, s: -0.12 }, orange: { h: 2, s: -0.08, l: 0.06 }, yellow: { s: -0.15 },
        green: { h: -10, s: -0.25 }, blue: { h: -5, s: -0.2 }, magenta: { s: -0.2 },
      }),
      SAT(0.92, { highSat: -0.3 }),
    ],
    variants: STD(
      V('Bright Airy', [MATTE(0.03)], 1, [EXP(0.3)]),
      V('Studio Neutral', [WB(-0.05, -0.02)]),
      V('Warm Skin', [WB(0.1), HSL({ orange: { s: 0.05, l: 0.03 } })]),
    ),
  },
  {
    id: '09_Road_Runner', short: 'RoadRunner', title: 'Road Runner',
    desc: 'High-energy action look. Punchy contrast, vivid colour, crisp blacks, cool shadows and warm highlights.',
    base: [
      C(0.3, 0.45),
      LC([[0, 0], [0.06, 0.04], [0.5, 0.5], [1, 1]]),
      SPLIT(205, 0.05, 30, 0.04),
      HSL({ red: { s: 0.1 }, orange: { s: 0.05 }, aqua: { s: 0.1 }, blue: { s: 0.1, l: -0.1 } }),
      SAT(1.15, { vibrance: 0.1 }),
    ],
    variants: STD(
      V('Asphalt', [WB(-0.12), SAT(0.75)]),
      V('Sunset Drive', [WB(0.25), SPLIT(0, 0, 25, 0.05)]),
      V('Night Neon', [SPLIT(195, 0.07, 320, 0.05), HSL({ magenta: { s: 0.2 }, purple: { s: 0.15 } })]),
    ),
  },
  {
    id: '10_Moody_Aqua', short: 'MoodyAqua', title: 'Moody Aqua',
    desc: 'Cool, teal-leaning mood. Greens pushed toward aqua and desaturated, lowered exposure, soft matte.',
    base: [
      EXP(-0.2),
      C(0.12, 0.45),
      MATTE(0.04),
      WB(-0.1),
      SPLIT(185, 0.09, 35, 0.03),
      HSL({
        red: { s: -0.15 }, orange: { s: -0.05 }, yellow: { h: -5, s: -0.35 }, green: { h: 35, s: -0.45, l: -0.1 },
        aqua: { h: -5, s: 0.15, l: -0.05 }, blue: { h: -20, s: -0.1 },
      }),
      SAT(0.85),
    ],
    variants: STD(
      V('Deep Ocean', [SPLIT(190, 0.06, 0, 0), C(0.08)], 1, [EXP(-0.15)]),
      V('Mint Fade', [MATTE(0.05, 0.03), SAT(0.9)], 1, [EXP(0.2)]),
      V('Warm Skin Aqua', [WB(0.1), HSL({ orange: { s: 0.12, l: 0.04 } })]),
    ),
  },
  {
    id: '11_Lomography', short: 'Lomography', title: 'Lomography',
    desc: 'Toy-camera cross-process. Oversaturated, yellow-green highlights, blue shadows, hard contrast.',
    base: [
      C(0.1, 0.45),
      CURVE({
        r: [[0, 0], [0.25, 0.2], [0.5, 0.53], [0.75, 0.82], [1, 1]],
        g: [[0, 0], [0.25, 0.22], [0.5, 0.52], [0.75, 0.8], [1, 1]],
        b: [[0, 0.08], [0.25, 0.25], [0.5, 0.46], [0.75, 0.68], [1, 0.88]],
      }),
      SAT(1.25),
    ],
    variants: STD(
      V('Redscale', [MIX([[1.1, 0.1, -0.2], [0.25, 0.7, 0.05], [0.05, 0.15, 0.6]]), WB(0.3)]),
      V('Purple Chrome', [HSL({ green: { h: 130, s: 0.05 }, yellow: { h: 45 }, aqua: { h: 70 }, blue: { h: 20 } })]),
      V('X-Pro Green', [CURVE({ g: [[0, 0], [0.5, 0.55], [1, 1]], r: [[0, 0], [0.5, 0.47], [1, 1]] }), SPLIT(180, 0.05, 0, 0)]),
    ),
  },
  {
    id: '12_Kodak_Portra_Standard', short: 'KodakPortra', title: 'Kodak Portra (Standard)',
    desc: 'General Kodak Portra negative. Warm gold highlights, slightly faded blacks, soft olive greens.',
    base: [
      LC([[0, 0.035], [0.2, 0.2], [0.5, 0.52], [0.8, 0.8], [1, 0.96]]),
      WB(0.15),
      HSL({
        orange: { l: 0.04 }, yellow: { h: -5, s: -0.05 }, green: { h: -18, s: -0.3 },
        blue: { h: -10, s: -0.25, l: 0.05 },
      }),
      SPLIT(170, 0.04, 45, 0.05),
      SAT(0.97),
    ],
    variants: STD(
      V('Faded', [MATTE(0.05, 0.03), SAT(0.9)]),
      V('Sunny', [WB(0.15)], 1, [EXP(0.2)]),
      V('Cool', [WB(-0.15), SPLIT(195, 0.03, 0, 0)]),
    ),
  },
  {
    id: '13_Elite_Chrome', short: 'EliteChrome', title: 'Elite Chrome',
    desc: 'Kodak Elite Chrome E-6 slide. Vivid, cool-neutral, deep contrast, strong blues and greens.',
    base: [
      C(0.25, 0.45),
      LC([[0, 0], [0.06, 0.04], [0.5, 0.5], [1, 1]]),
      WB(-0.05, 0.03),
      HSL({
        red: { s: 0.1 }, yellow: { s: 0.05 }, green: { h: 5, s: 0.1 }, aqua: { s: 0.15 },
        blue: { h: -5, s: 0.2, l: -0.1 },
      }),
      SAT(1.18),
    ],
    variants: STD(
      V('Warm Chrome', [WB(0.2)]),
      V('Vivid Nature', [HSL({ green: { s: 0.15, l: -0.05 }, yellow: { h: 5, s: 0.1 } })]),
      V('Cross Chrome', [CURVE({ b: [[0, 0.04], [0.5, 0.5], [1, 0.94]], g: [[0, 0], [0.5, 0.52], [1, 1]] })]),
    ),
  },
  {
    id: '14_Brooklyn', short: 'Brooklyn', title: 'Brooklyn',
    desc: 'Urban and gritty. Cool steel tones, muted warm colours except skin, concrete greys, deep blues.',
    base: [
      C(0.18, 0.45),
      WB(-0.12),
      SPLIT(205, 0.07, 40, 0.03),
      HSL({
        red: { s: -0.25 }, orange: { s: -0.05 }, yellow: { h: -5, s: -0.45 }, green: { h: 20, s: -0.5 },
        blue: { s: 0.05, l: -0.1 },
      }),
      MATTE(0.03),
      SAT(0.8),
    ],
    variants: STD(
      V('Concrete', [SAT(0.75)]),
      V('Night Street', [SPLIT(190, 0.05, 0, 0)], 1, [EXP(-0.25)]),
      V('Warm Brick', [WB(0.2), HSL({ red: { s: 0.25 }, orange: { s: 0.1 } })]),
    ),
  },
  {
    id: '15_Hollywood', short: 'Hollywood', title: 'Hollywood',
    desc: 'Blockbuster teal and orange. Strong contrast, warm skin against teal shadows, rolled highlights.',
    base: [
      C(0.2, 0.43),
      LC([[0, 0], [0.8, 0.8], [0.95, 0.93], [1, 0.97]]),
      SPLIT(190, 0.1, 32, 0.06),
      HSL({
        red: { h: 5, s: -0.05 }, orange: { h: 2, s: 0.08 }, yellow: { h: -10, s: -0.15 },
        green: { h: 40, s: -0.3 }, aqua: { s: 0.1 }, blue: { h: -15 },
      }),
    ],
    variants: STD(
      V('Action Blockbuster', [SPLIT(190, 0.05, 30, 0.03), C(0.1), SAT(1.08)]),
      V('Drama Desat', [SAT(0.7), HSL({ orange: { s: 0.1 } })]),
      V('Golden Epic', [WB(0.25), SPLIT(0, 0, 40, 0.05)]),
    ),
  },
  {
    id: '16_Creatives', short: 'Creatives', title: 'Creatives',
    desc: 'Stylised art-house mood. Faded matte, indigo shadows, peach highlights, muted greens.',
    base: [
      MATTE(0.06, 0.03),
      C(0.05),
      SPLIT(260, 0.07, 25, 0.06),
      HSL({ yellow: { s: -0.2 }, green: { h: 20, s: -0.35 }, blue: { h: 10, s: -0.1 } }),
      SAT(0.88),
    ],
    variants: STD(
      V('Pastel Dream', [MATTE(0.04), SAT(0.85)], 1, [EXP(0.25)]),
      V('Indie Teal', [SPLIT(185, 0.08, 30, 0.02)], 0.6),
      V('Magenta Mood', [WB(0, 0.25), SPLIT(320, 0.05, 0, 0)]),
    ),
  },
  {
    id: '17_Vintage_Fox', short: 'VintageFox', title: 'Vintage Fox',
    desc: 'Retro warm and faded. Milky shadows, soft yellowed highlights, dusty blues and greens.',
    base: [
      LC([[0, 0.07], [0.2, 0.2], [0.5, 0.5], [0.8, 0.78], [1, 0.93]]),
      WB(0.25),
      SPLIT(160, 0.04, 45, 0.07),
      HSL({ red: { h: 8, s: -0.1 }, green: { h: -20, s: -0.3 }, blue: { h: -10, s: -0.35 } }),
      SAT(0.85),
    ],
    variants: STD(
      V('70s Sepia', [WB(0.3), SAT(0.65)]),
      V('Faded Polaroid', [CURVE({ b: [[0, 0.06], [1, 0.95]], r: [[0, 0.02], [1, 1]] }), SPLIT(185, 0.05, 0, 0), MATTE(0.03)]),
      V('Rusty Orange', [HSL({ orange: { s: 0.15 }, red: { h: 10, s: 0.1 }, yellow: { h: -10 } }), C(0.08)]),
    ),
  },
  {
    id: '18_Fast_Film', short: 'FastFilm', title: 'Fast Film',
    desc: 'High-ISO film stock. Gritty contrast, lifted greenish blacks, slightly muted colour.',
    base: [
      C(0.18, 0.45),
      MATTE(0.04),
      SPLIT(150, 0.05, 45, 0.04),
      HSL({ red: { s: 0.05 }, green: { s: -0.2 } }),
      SAT(0.9),
    ],
    variants: STD(
      V('Pushed', [C(0.12), SAT(1.1)]),
      V('Low Light Cool', [WB(-0.15), SPLIT(195, 0.04, 0, 0)]),
      V('Doc Neutral', [SAT(1.03)], 0.5),
    ),
  },
  {
    id: '19_Dusk', short: 'Dusk', title: 'Dusk',
    desc: 'Twilight mood. Deep blues sliding to violet, soft magenta, warm peach skin, lowered exposure.',
    base: [
      EXP(-0.15),
      C(0.1),
      WB(-0.15, 0.08),
      SPLIT(240, 0.08, 20, 0.05),
      HSL({
        orange: { h: -5, s: 0.05 }, green: { h: 30, s: -0.4 }, aqua: { h: 20, s: -0.1 },
        blue: { h: 15, s: 0.1 }, purple: { s: 0.1 }, magenta: { s: 0.1 },
      }),
      MATTE(0.03),
      SAT(0.95),
    ],
    variants: STD(
      V('Blue Hour', [WB(-0.15, -0.05), SPLIT(225, 0.05, 0, 0)]),
      V('Pink Dusk', [SPLIT(0, 0, 340, 0.06), WB(0.05, 0.1)]),
      V('Night Fall', [C(0.08), SAT(0.85)], 1, [EXP(-0.3)]),
    ),
  },
  {
    id: '20_Portrait', short: 'Portrait', title: 'Portrait',
    desc: 'Skin-first look. Soft contrast, warm luminous skin, calm backgrounds.',
    base: [
      LC([[0, 0.015], [0.25, 0.25], [0.5, 0.515], [0.8, 0.81], [1, 0.975]]),
      WB(0.08),
      HSL({
        red: { h: 6, s: -0.12, l: 0.03 }, orange: { h: 2, s: -0.05, l: 0.08 }, yellow: { s: -0.15 },
        green: { s: -0.3 }, blue: { s: -0.15 },
      }),
      SAT(0.95, { highSat: -0.2 }),
    ],
    variants: STD(
      V('Bright Clean', [MATTE(0.02)], 1, [EXP(0.25)]),
      V('Warm Golden', [WB(0.15), SPLIT(0, 0, 40, 0.04)]),
      V('Moody Portrait', [C(0.15), SPLIT(200, 0.05, 0, 0), SAT(0.85)], 1, [EXP(-0.25)]),
    ),
  },
  {
    id: '21_Lightroom_Aesthetic', short: 'LightroomAesthetic', title: 'Lightroom Aesthetic',
    desc: 'Instagram-style bright matte. Warm pastel tones, glowing skin, faded greens and soft blues.',
    base: [
      EXP(0.2),
      MATTE(0.07, 0.02),
      C(0.05),
      WB(0.15),
      HSL({
        red: { h: 5 }, orange: { l: 0.1 }, yellow: { h: -15, s: -0.3 }, green: { h: -20, s: -0.5, l: 0.1 },
        aqua: { s: -0.3 }, blue: { h: -10, s: -0.3, l: 0.1 },
      }),
      SPLIT(200, 0.03, 35, 0.05),
      SAT(0.9),
    ],
    variants: STD(
      V('Cream Beige', [WB(0.1), SAT(0.8), SPLIT(0, 0, 45, 0.04)]),
      V('Clean White', [WB(-0.22), MATTE(-0.03), SAT(0.95)], 1, [EXP(0.1)]),
      V('Peach Pastel', [SPLIT(0, 0, 20, 0.05), HSL({ orange: { h: -4, s: 0.05 } })]),
    ),
  },
  {
    id: '22_Dark_Aesthetic', short: 'DarkAesthetic', title: 'Dark Aesthetic',
    desc: 'Dark and moody. Low exposure, faded crushed blacks, dull highlights, desaturated cool world, warm skin.',
    base: [
      EXP(-0.3),
      C(0.15),
      MATTE(0.05, 0.08),
      SPLIT(180, 0.06, 35, 0.04),
      HSL({
        red: { s: -0.2 }, orange: { s: 0.05 }, yellow: { s: -0.5, l: -0.1 }, green: { h: -10, s: -0.6, l: -0.2 },
        aqua: { s: -0.3 }, blue: { s: -0.4, l: -0.15 },
      }),
      SAT(0.75),
    ],
    variants: STD(
      V('Dark Teal', [SPLIT(185, 0.07, 0, 0), WB(-0.1)]),
      V('Dark Brown', [WB(0.4), SPLIT(30, 0.07, 38, 0.06), HSL({ blue: { s: -0.3 }, aqua: { h: -40, s: -0.3 } })]),
      V('Noir', [SAT(0.12)]),
    ),
  },
  {
    id: '23_Fujifilm_Simulations', short: 'Fujifilm', title: 'Fujifilm Simulation Looks',
    desc: 'Fujifilm film simulation approximations, each as its own LUT.',
    variants: [
      { name: 'Provia Standard', ops: [C(0.12), SAT(1.05), HSL({ blue: { s: 0.05 }, green: { s: 0.05 } })] },
      {
        name: 'Velvia Vivid',
        ops: [C(0.25), LC([[0, 0], [0.06, 0.04], [0.5, 0.5], [1, 1]]), WB(0, 0.03), SAT(1.3),
          HSL({ red: { s: 0.1 }, green: { s: 0.15 }, blue: { s: 0.15, l: -0.1 }, magenta: { s: 0.1 } })],
      },
      {
        name: 'Astia Soft',
        ops: [LC([[0, 0.01], [0.25, 0.25], [0.5, 0.51], [0.8, 0.8], [1, 0.98]]), SAT(1.05),
          HSL({ orange: { s: -0.05, l: 0.05 }, blue: { s: 0.08 }, green: { s: 0.05 } })],
      },
      {
        name: 'Classic Chrome',
        ops: [C(0.15), LC([[0, 0], [0.08, 0.06], [0.5, 0.5], [1, 0.98]]), WB(0.03, -0.02), SPLIT(190, 0.03, 0, 0),
          HSL({ red: { h: 5, s: -0.2 }, yellow: { s: -0.15 }, green: { h: -10, s: -0.25 }, blue: { h: -12, s: -0.15, l: -0.1 } }),
          SAT(0.8)],
      },
      {
        name: 'Classic Negative',
        ops: [C(0.2),
          CURVE({ r: [[0, 0], [0.25, 0.22], [0.5, 0.5], [0.75, 0.79], [1, 1]], b: [[0, 0.04], [0.25, 0.26], [0.5, 0.5], [0.75, 0.72], [1, 0.95]] }),
          HSL({ red: { h: -5, s: -0.1 }, yellow: { h: -8, s: -0.2 }, green: { h: 20, s: -0.2 }, blue: { h: -8 } }),
          SAT(0.85)],
      },
      {
        name: 'Eterna Cinema',
        ops: [LC([[0, 0.03], [0.25, 0.25], [0.5, 0.5], [0.75, 0.73], [1, 0.95]]), SPLIT(185, 0.04, 0, 0),
          HSL({ green: { h: -10, s: -0.2 }, orange: { s: 0.05 } }), SAT(0.7, { highSat: -0.3 })],
      },
      {
        name: 'Eterna Bleach Bypass',
        ops: [C(0.3, 0.45, 'luma'), LC([[0, 0.02], [0.5, 0.5], [1, 0.96]]), SAT(0.45), SPLIT(195, 0.03, 0, 0)],
      },
      { name: 'Pro Neg Hi', ops: [C(0.1), SAT(0.95), HSL({ orange: { l: 0.04, s: -0.03 }, red: { s: -0.05 } })] },
      {
        name: 'Nostalgic Neg',
        ops: [LC([[0, 0.02], [0.25, 0.25], [0.5, 0.52], [0.8, 0.8], [1, 0.96]]), WB(0.2), SPLIT(0, 0, 40, 0.07),
          HSL({ yellow: { h: -5, s: 0.05 }, blue: { s: -0.15 } }), SAT(0.95)],
      },
      {
        name: 'Reala Ace',
        ops: [C(0.08), SAT(1.0), HSL({ green: { h: -3, s: -0.05 }, blue: { s: 0.05 }, orange: { l: 0.03 } })],
      },
      {
        name: 'Acros Mono',
        ops: [MIX([[0.35, 0.55, 0.1], [0.35, 0.55, 0.1], [0.35, 0.55, 0.1]]), C(0.18), LC([[0, 0], [0.06, 0.04], [0.5, 0.5], [1, 1]])],
      },
    ],
  },
];

// Expand a look into concrete LUT jobs.
export function expandLook(look) {
  return look.variants.map((v, i) => {
    let ops;
    if (v.ops) ops = v.ops;
    else {
      const k = v.k ?? 1;
      ops = [
        ...(v.pre || []),
        ...look.base.map((o) => ({ ...o, k: (o.k ?? 1) * k })),
        ...(v.extra || []),
      ];
    }
    const idx = String(i + 1).padStart(2, '0');
    const tag = v.name.replace(/\+/g, 'plus').replace(/[^A-Za-z0-9]+/g, '_').replace(/_+$/, '');
    return {
      name: v.name,
      file: `Lancea_${look.short}_${idx}_${tag}Rec709.cube`,
      title: `Lancea ${look.title} - ${v.name} (Rec.709)`,
      ops,
    };
  });
}
