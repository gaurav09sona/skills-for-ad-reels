// @template — placeholder; init.mjs replaces it from storyboard.json + scan.json.
// The film's brand. Take every value from the product's own design tokens, CSS or source;
// don't invent colours or weights the product doesn't use. Paths are relative to demo.html.
window.BRAND = {
  // The film's personality — pick it BEFORE colours (references/direction.md). It drives the music
  // (key, tempo, chords, rhythm, timbre) and the motion (hook, wipe, springs, background, alignment).
  // archetype: 'playful' | 'precise' | 'bold' | 'calm' | 'noir'. seed: any string unique to the
  // product; it varies key, tempo, progression and pattern. Override single fields in music / motion
  // (see direction.js), e.g. music: { mode: 'minor', bpmFixed: 90 }, motion: { wipe: 'drop' }.
  // finish: 'premium' (default; storytelling.md §11: quiet void ground, colour only on the UI and one
  // accent word, glide cuts, sparse sound), 'lively' (ring wipes, brand gradients, highlighter, full Foley)
  // or 'expressive' (maxx "go nuts", §12: the hook on backgrounds[0] with light type and glowing echoes,
  // loud brand grounds, a knockout highlighter, full Foley, ≤6 cues and the whole toolkit's budget).
  direction: { archetype: 'playful', finish: 'premium', seed: 'Product', music: {}, motion: {} },
  font: {
    family: 'Inter',
    src: 'assets/font.woff2', // a woff2 copied from the product; null to rely on an installed font
    weight: 500,
    tracking: '-0.045em', // display tracking for hook / end card
  },
  paper: '#f4f2ef', // ground for the hook and end card (the product's window/page colour)
  ink: '#0a0a0a',
  muted: '#666666',
  marker: '#fbff00', // the accent: the <mk> word's colour (premium) or highlighter (lively, expressive), and the click ripple
  void: '#0b0b0d', // premium: the quiet ground behind the hook and every scene (the app's own near-black)
  voidInk: '#f5f5f7', // type on the void (and on expressive's dark hook)
  markInk: null, // expressive: the highlighted word knocks out to this colour as the block draws (≥3:1 on marker)
  emphasis: 'color', // <mk> words: 'color' (turn the accent) or 'mark' (a highlighter block draws in)

  // Behind the product window: CSS backgrounds or image paths (the brand gradient), cycled per scene.
  backgrounds: [
    'linear-gradient(160deg, #91e5f5 0%, #b7beee 35%, #e7b1db 60%, #f6944c 100%)',
    'linear-gradient(200deg, #ddf678 0%, #f3f64c 20%, #e7b1db 65%, #91e5f5 100%)',
  ],
  grain: 0.35, // film grain over the backgrounds (0 to turn off)
  window: { radius: 26, ground: '#f4f2ef', edge: null }, // match the product's own radius and page colour; edge = a 1px rim colour on a dark void

  // Scene transitions: three concentric rings in brand colours, cycled per cut.
  wipes: [
    ['#e896d8', '#66e6ff', '#d9ff43'],
    ['#a0aaf5', '#e896d8', '#fbff00'],
    ['#4cc0c8', '#d9ff43', '#66e6ff'],
  ],
  hookExit: 'blur', // 'blur' (soft dissolve) or 'ghost' (the headline splits into coloured echoes)
  ghosts: ['#e896d8', '#66e6ff', '#c6e800'],

  // End card logo: an image (exact asset from the product) or null to set `wordmark` as text.
  logo: null, // e.g. { src: 'assets/logo.png', h: 150 }
  wordmark: 'Product',

  // Optional brand illustrations / mascots, by name. A plain path, or a sprite-sheet cell:
  // { src: 'assets/sheet.png', size: '400% 200%', pos: '33.333% 0' }
  sprites: {},

  // Captions are deliberately quiet: readable, never loud. They sit in the gradient band under
  // the product window (so they never cover the UI), on a soft frosted chip, and the key word gets
  // a thin brand-colour underline rather than a highlighter block. No dark pill.
  caption: {
    style: 'frost', // 'frost' (soft light chip) or 'plain' (text only, soft shadow — needs a calm background)
    size: 40,
    weight: 500,
    ink: '#1d1f23',
    chip: 'rgb(255 255 255 / 0.72)',
    edge: 'rgb(255 255 255 / 0.65)',
    underline: '#ff6a00', // the product's accent
    sprite: false, // a small illustration before the words
    sound: false, // a soft tick under each caption
  },
  cursor: { fill: '#0a0a0a', stroke: '#ffffff' },
}
