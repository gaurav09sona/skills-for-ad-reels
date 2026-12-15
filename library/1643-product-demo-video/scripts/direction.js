// Creative direction: turns BRAND.direction ({ archetype, finish?, seed, music?, motion?, sound? }) into concrete
// music + motion settings, so each product gets its own sound and movement, not one template.
// Loaded by demo.html and audio.html after brand.js. Archetypes are starting points: pick one that
// fits the product's personality (references/direction.md), then override single fields in brand.js.
// The seed (default: the product's wordmark) varies key, tempo, progression and pattern, so two
// products on the same archetype still sound different.
(() => {
  const MODES = {
    major: [0, 2, 4, 5, 7, 9, 11], minor: [0, 2, 3, 5, 7, 8, 10], dorian: [0, 2, 3, 5, 7, 9, 10],
    lydian: [0, 2, 4, 6, 7, 9, 11], mixolydian: [0, 2, 4, 5, 7, 9, 10], phrygian: [0, 1, 3, 5, 7, 8, 10],
  }
  // motion: hook 'rise'|'mask'|'fade' · wipe 'glide'|'circle'|'slide'|'diag'|'drop' · bg 'drift'|'still' ·
  // frame 'window'|'tilt'|'bleed' · zoom = push-in for reading · speed/maxLen = take pace and longest
  // scene (init.mjs) · lead = s the camera settles before a press · hookLen = hook seconds.
  // Arp patterns are step indices into the chord (null = rest); length = steps per bar (8 or 16).
  const ARCH = {
    playful: { // friendly consumer apps, creative tools, kids, community
      music: { mode: 'major', bpm: [108, 120], roots: [53, 55, 57, 58], progs: [[0, 2, 3, 4], [0, 5, 3, 4], [0, 3, 0, 4], [3, 4, 2, 5]],
        pad: { wave: 'triangle', lp: 1700, peak: 0.03, attack: 0.5 }, sub: { wave: 'sine', peak: 0.16 },
        arp: { on: true, wave: 'sine', octave: 1, peak: 0.07, decay: 0.32, pats: [[0, 1, 2, 3, 2, 1, 3, 2], [0, 2, 1, 3, 2, 3, 1, 2], [0, 1, 2, 1, 3, 2, 1, 0]] },
        kick: 'none', hat: 'off', swing: 0.0, level: 0.5 },
      motion: { hook: 'rise', hookSpring: [210, 13], winSpring: [150, 16], wipe: 'circle', wipeD: 0.36, bg: 'drift', hookAlign: 'center', capRadius: 18,
        frame: 'window', zoom: 1.45, speed: 1.1, maxLen: 5, lead: 0.5, hookLen: 2.3 },
    },
    precise: { // fintech, dev tools, B2B SaaS, data, productivity
      music: { mode: 'dorian', bpm: [96, 104], roots: [50, 52, 55, 57], progs: [[0, 3, 0, 4], [0, 5, 2, 4], [1, 4, 0, 0], [0, 2, 3, 4]],
        pad: { wave: 'sine', lp: 1100, peak: 0.022, attack: 0.9 }, sub: { wave: 'sine', peak: 0.12 },
        arp: { on: true, wave: 'triangle', octave: 1, peak: 0.05, decay: 0.18, pats: [[0, null, 2, null, 1, null, 3, null, 2, null, 1, null, 3, null, 2, null], [0, 2, null, 1, 3, null, 2, null, 0, null, 3, 2, null, 1, null, null]] },
        kick: 'half', hat: 'none', swing: 0.0, level: 0.42 },
      motion: { hook: 'mask', hookSpring: [320, 28], winSpring: [260, 30], wipe: 'slide', wipeD: 0.3, bg: 'still', hookAlign: 'left', capRadius: 8,
        frame: 'window', zoom: 1.4, speed: 1.05, maxLen: 5.5, lead: 0.6, hookLen: 2.3 },
    },
    bold: { // launches, sports, fitness, commerce, anything loud and fast
      music: { mode: 'mixolydian', bpm: [122, 130], roots: [50, 52, 53, 55], progs: [[0, 6, 3, 4], [0, 3, 6, 4], [0, 0, 6, 3], [5, 3, 0, 4]],
        pad: { wave: 'sawtooth', lp: 900, peak: 0.016, attack: 0.2 }, sub: { wave: 'sawtooth', peak: 0.1 },
        arp: { on: true, wave: 'square', octave: 1, peak: 0.035, decay: 0.12, pats: [[0, 0, 2, 0, 3, 0, 2, 0, 0, 0, 2, 0, 3, 2, 1, 0], [0, null, 1, 2, 0, null, 3, 2, 0, null, 1, 2, 3, null, 2, 1]] },
        kick: 'four', hat: '16th', swing: 0.0, level: 0.5 },
      motion: { hook: 'rise', hookSpring: [320, 17], winSpring: [230, 15], wipe: 'diag', wipeD: 0.28, bg: 'drift', hookAlign: 'center', capRadius: 6,
        frame: 'tilt', zoom: 1.6, speed: 1.2, maxLen: 4.2, lead: 0.35, hookLen: 2.0 },
    },
    calm: { // wellness, journaling, editorial, reading, design-forward, slow software
      music: { mode: 'lydian', bpm: [68, 78], roots: [48, 50, 53, 55], progs: [[0, 4, 5, 3], [0, 1, 0, 4], [3, 0, 4, 5], [0, 2, 3, 0]],
        pad: { wave: 'sine', lp: 1400, peak: 0.034, attack: 1.4 }, sub: { wave: 'sine', peak: 0.1 },
        arp: { on: true, wave: 'sine', octave: 2, peak: 0.045, decay: 0.9, pats: [[0, null, null, 2, null, null, 1, null], [null, 1, null, null, 3, null, null, 2]] },
        kick: 'none', hat: 'none', swing: 0.0, level: 0.55 },
      motion: { hook: 'fade', hookSpring: [90, 16], winSpring: [80, 18], wipe: 'drop', wipeD: 0.55, bg: 'drift', hookAlign: 'center', capRadius: 28,
        frame: 'window', zoom: 1.3, speed: 1.0, maxLen: 6, lead: 0.7, hookLen: 2.6 },
    },
    noir: { // AI, security, gaming, infra, anything dark, technical or intense
      music: { mode: 'phrygian', bpm: [88, 98], roots: [43, 45, 46, 48], progs: [[0, 0, 5, 4], [0, 1, 0, 5], [0, 5, 3, 4], [0, 3, 1, 0]],
        pad: { wave: 'sawtooth', lp: 650, peak: 0.02, attack: 1.0 }, sub: { wave: 'sine', peak: 0.24 },
        arp: { on: true, wave: 'square', octave: 0, peak: 0.03, decay: 0.2, pats: [[0, 0, 1, 0, 0, 2, 0, 1, 0, 0, 1, 0, 0, 3, 0, 2], [0, null, 0, 1, null, 0, 2, null, 0, null, 1, 0, null, 3, 2, null]] },
        kick: 'half', hat: '16th', swing: 0.12, level: 0.48 },
      motion: { hook: 'mask', hookSpring: [260, 26], winSpring: [200, 24], wipe: 'slide', wipeD: 0.34, bg: 'still', hookAlign: 'left', capRadius: 4,
        frame: 'window', zoom: 1.5, speed: 1.05, maxLen: 5.5, lead: 0.5, hookLen: 2.3 },
    },
  }

  // The finish (storytelling.md §11–12), separate from the archetype. 'premium' (default) is restraint, after
  // how Apple's product films are cut: a quiet void ground, colour only on the product and one accent word,
  // invisible gliding cuts, and almost no sound effects. 'lively' keeps the archetype's ring wipes, brand
  // gradients, highlighter and full Foley. 'expressive' (maxx: "go nuts") is lively turned up and opened
  // to the whole toolkit: a dark brand hook with glowing echoes, the brand's loudest gradient on the
  // differentiator, a knockout highlighter, full Foley and up to 6 cues. Explicit direction.motion fields still win.
  const FINISH = {
    premium: { motion: { wipe: 'glide', wipeD: 0.5 }, sound: { sfx: 'sparse', cues: 3, roles: 3 } },
    lively: { motion: {}, sound: { sfx: 'full', cues: 99, roles: 4 } },
    expressive: { motion: {}, sound: { sfx: 'full', cues: 6, roles: 8 } },
  }

  const hash = (s) => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return h >>> 0 }
  const pickBy = (h, arr, salt) => arr[hash(h + ':' + salt) % arr.length]

  window.resolveDirection = (B) => {
    const d = B.direction || {}
    const name = ARCH[d.archetype] ? d.archetype : 'playful'
    const seed = d.seed || B.wordmark || B.font.family
    const base = ARCH[name]
    const m = { ...base.music, ...(d.music || {}) }
    const finish = FINISH[d.finish] ? d.finish : 'premium'
    const mo = { ...base.motion, ...FINISH[finish].motion, ...(d.motion || {}) }
    const sound = { ...FINISH[finish].sound, ...(d.sound || {}) }
    const scale = MODES[m.mode] || MODES.major
    const root = m.root ?? pickBy(seed, m.roots, 'root')
    const bpm = m.bpmFixed ?? Math.round(m.bpm[0] + (hash(seed + ':bpm') % (m.bpm[1] - m.bpm[0] + 1)))
    const prog = m.prog || pickBy(seed, m.progs, 'prog')
    const pat = m.pat || pickBy(seed, m.arp.pats, 'pat')
    // Seventh chords stacked in thirds on each scale degree.
    const chord = (deg, oct = 0) => [0, 2, 4, 6].map((i) => { const x = deg + i; return root + scale[x % 7] + 12 * (Math.floor(x / 7) + oct) })
    const chords = prog.map((deg) => chord(deg))
    const tonic = chord(0)
    return {
      name, seed, mode: m.mode, bpm, root, scale, chords, pat,
      bloom: [tonic[0], tonic[1] + 12, tonic[2] + 12, tonic[3] + 12, tonic[0] + 24, tonic[2] + 24, tonic[3] + 24],
      music: m, motion: mo, finish, sound,
      // A rising run through the key, used for hook pops and run cues.
      keyNotes: [0, 1, 2, 3, 4, 5, 6, 7].map((i) => root + 24 + scale[i % 7] + 12 * Math.floor(i / 7)),
    }
  }
})()
