// storyboard.json (+ scan.json) → brand.js, capture.mjs, timeline.js: a working first cut with good
// defaults (push-in on each scene's key moment, captions timed to pass lint, wipes opening from the
// action, pace from the archetype). Then tune by editing those files; re-running only overwrites
// files that still carry the @template line, unless --force (or --only brand|capture|timeline).
//   node init.mjs [storyboard.json] [--force] [--only timeline]
//
// storyboard.json:
// { "product": "Name", "url": "http://localhost:5173/", "archetype": "precise", "mode": "normal", "finish": "premium",
//   "seed": "/* JS run in the page to store realistic data, then the page reloads */",
//   "hideCss": "", "scroller": null,
//   "hook": { "lines": ["Close the month", "in <mk>minutes</mk>."], "sub": "optional", "style": "mask" },
//   "scenes": [
//     { "id": "load", "path": "/", "load": true, "caption": "Everything <mk>in view</mk>." },
//     { "id": "export", "path": "/reports", "focus": "press", "caption": "One click to <mk>export</mk>.",
//       "steps": [["tap", "button:has-text(\"Export\")"], ["wait", 1500]], "cue": ["press", "ding"] }
//   ],
//   "end": { "tagline": "Books, <mk>closed</mk>.", "small": "product.com" } }
// Scene options: path, load (record the page load, no cursor), steps, focus (mark the camera pushes
// to; "tap" marks "press"), caption, cue [mark, kind, ...args], len, off, speed, zoom, bg, wipe,
// wipeD, glideDir, bgMotion, frame ('window'|'tilt'|'bleed'), lift.
// finish: 'premium' (default: void ground, glide cuts, accent-coloured key word, sparse sound) | 'lively' |
//   'expressive' (maxx "go nuts": dark brand hook with echoes, loud brand grounds, knockout highlighter, full Foley).
// Steps (film ms): ["tap", sel, mark?] ["to", sel, ms?, dx?, dy?] ["hover", sel, holdMs?] ["click"]
//   ["type", text, cps?] ["press", key] ["wait", ms] ["scroll", px|"max", ms?] ["mark", label]
//   ["goto", path] ["js", "code run in the page"] ["look", sel] (after the result appears: the camera pans
//   to it — use it whenever the payoff shows up away from the click, e.g. a toast or a side panel)
import fs from 'fs'
import path from 'path'
import { fileURLToPath } from 'url'

const ROOT = path.dirname(fileURLToPath(import.meta.url))
const args = process.argv.slice(2)
const force = args.includes('--force')
const oi = args.indexOf('--only')
const only = oi >= 0 ? args[oi + 1] : null
const sbPath = path.resolve(ROOT, args.find((a, i) => !a.startsWith('--') && args[i - 1] !== '--only') || 'storyboard.json')
const SB = JSON.parse(fs.readFileSync(sbPath, 'utf8'))
const scanPath = path.join(ROOT, 'scan.json')
const SCAN = fs.existsSync(scanPath) ? JSON.parse(fs.readFileSync(scanPath, 'utf8')) : null
globalThis.window = globalThis
await import(path.join(ROOT, 'direction.js'))
const FINISH = ['lively', 'expressive'].includes(SB.finish) ? SB.finish : 'premium'
const DIR = resolveDirection({ font: {}, wordmark: SB.product, direction: { archetype: SB.archetype, finish: FINISH, seed: SB.product } })
const MO = DIR.motion
const J = (v) => JSON.stringify(v)
const notes = []

const writable = (f) => {
  const kind = f.replace(/\.\w+$/, '')
  if (only && only !== kind) return false
  const p = path.join(ROOT, f)
  if (force || only === kind || !fs.existsSync(p) || fs.readFileSync(p, 'utf8').startsWith('// @template')) return true
  notes.push(`${f}: kept (already edited; use --force or --only ${kind} to regenerate)`)
  return false
}

/* ------------------------------------------------------------ brand.js */
const lum = (h) => { if (!/^#[0-9a-f]{6}$/i.test(h || '')) return 1; const [r, g, b] = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255); return 0.2126 * r + 0.7152 * g + 0.0722 * b }
const hex6 = (h) => /^#[0-9a-f]{6}$/i.test(h || '')
const mixHex = (a, b, t) => '#' + [1, 3, 5].map((i) => Math.round(parseInt(a.slice(i, i + 2), 16) * (1 - t) + parseInt(b.slice(i, i + 2), 16) * t).toString(16).padStart(2, '0')).join('')
async function fetchTo(src, base) {
  try {
    const u = new URL(src)
    const ext = (u.pathname.match(/\.(woff2|woff|ttf|otf|svg|png|webp|jpe?g)$/i) || [])[0] || ''
    const file = `assets/${base}${ext}`
    const r = await fetch(u)
    if (!r.ok) throw new Error(r.status)
    fs.writeFileSync(path.join(ROOT, file), Buffer.from(await r.arrayBuffer()))
    return file
  } catch (e) { notes.push(`couldn't fetch ${src} (${e.message}) — copy it into assets/ by hand`); return null }
}
if (writable('brand.js')) {
  fs.mkdirSync(path.join(ROOT, 'assets'), { recursive: true })
  const h = SCAN?.pages?.[0] || {}, c = h.computed || {}
  const paper = c.paper || '#f4f2ef', ink = c.ink || '#0a0a0a', dark = lum(paper) < 0.4
  // Muted: a text colour of the app's that sits between ink and paper (not its white button text).
  const grey = (h) => { const v = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)); return Math.max(...v) - Math.min(...v) < 40 }
  const muted = (c.text || []).find((x) => x !== ink && hex6(x) && grey(x) && Math.abs(lum(x) - lum(paper)) > 0.3 && Math.abs(lum(x) - lum(ink)) > 0.12) || (hex6(ink) && hex6(paper) ? mixHex(ink, paper, 0.45) : dark ? '#a0a0a8' : '#666666')
  // Prefer the brand's named tokens (design intent) over colours measured on screen.
  const vc = Object.fromEntries((h.vars?.color || []).filter(([, v]) => /^#[0-9a-f]{6}$/i.test(v)))
  const named = (re) => Object.entries(vc).find(([k]) => re.test(k))?.[1]
  const acc = named(/primary|brand(?!-?accent)/i) || (c.accents || [])[0] || '#ff6a00'
  const acc2 = named(/accent|secondary|highlight/i) || (c.accents || []).find((x) => x !== acc) || acc
  const mix = (a, pct, b = paper) => `color-mix(in oklab, ${a} ${pct}%, ${b})`
  const brandGrads = [...(h.vars?.gradient || []).map(([, v]) => v), ...(c.gradients || [])].filter((g) => /^(linear|radial|conic)-gradient/.test(g)).slice(0, 3)
  // One brand gradient → add a turned copy so scenes alternate.
  if (brandGrads.length === 1) brandGrads.push(brandGrads[0].replace(/(\d+)deg/, (_, d) => `${(+d + 150) % 360}deg`))
  const backgrounds = brandGrads.length ? brandGrads : [
    `linear-gradient(160deg, ${mix(acc, 55)} 0%, ${mix(acc2, 28)} 55%, ${mix(acc, 14)} 100%)`,
    `linear-gradient(200deg, ${mix(acc2, 45)} 0%, ${mix(acc, 22)} 60%, ${mix(acc2, 12)} 100%)`,
  ]
  let fontSrc = null
  const ff = (h.fontFiles || []).filter((f) => f.family === c.headFont)
  const best = ff.sort((a, b) => Math.abs(parseInt(a.weight) - +c.headWeight) - Math.abs(parseInt(b.weight) - +c.headWeight))[0]
  if (best) fontSrc = await fetchTo(best.url, 'font')
  let logo = null
  const lg = (h.logos || [])[0]
  if (lg?.svg) { fs.writeFileSync(path.join(ROOT, 'assets/logo.svg'), lg.svg.replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg"')); logo = { src: 'assets/logo.svg', h: lg.w / lg.h > 2 ? 130 : 180 } }
  else if (lg?.src) { const f = await fetchTo(lg.src, 'logo'); if (f) logo = { src: f, h: lg.w / (lg.h || 1) > 2 ? 130 : 180 } }
  const radius = Math.min(32, Math.max(10, Math.round(parseFloat((c.radius || [])[0]) * 1.1) || 22))
  const weight = Math.max(400, +c.headWeight || 500)
  const tr = parseFloat(c.headTracking) / (parseFloat(c.headSize) || 16) // px → em
  const tracking = Number.isFinite(tr) && tr < 0 ? `'${Math.max(-0.06, tr - 0.012).toFixed(3)}em'` : `'-0.035em'` // display sizes want a touch tighter
  const capChip = dark ? 'rgb(20 20 24 / 0.62)' : 'rgb(255 255 255 / 0.72)'
  // Premium (storytelling.md §11): a void ground the colour of the app's own near-black (a touch of the
  // brand's hue, never #000), light type on it, the accent at full strength for the one loud word, and a
  // rim so a dark UI still separates. The brand's gradient is kept as the one flash (backgrounds[1]).
  const P = FINISH === 'premium', X = FINISH === 'expressive'
  const inkDark = hex6(ink) && lum(ink) < 0.08 ? ink : '#0b0b0d'
  const voidC = dark && hex6(paper) ? mixHex(paper, '#000000', 0.45) : hex6(acc) ? mixHex(mixHex(inkDark, '#000000', 0.2), acc, 0.015) : inkDark
  const voidInk = !dark && hex6(paper) && lum(paper) > 0.8 ? paper : '#f5f5f7'
  const accLift = hex6(acc) && lum(acc) < 0.3 ? mixHex(acc, '#ffffff', 0.35) : acc // readable on the void
  // Expressive (storytelling.md §12): the colour script turned up. [0] a deep brand ground (the hook, and the
  // scenes between the loud ones), then the brand's own gradients at full strength; the loudest ([1]) goes
  // on the differentiator. The highlighter is the accent at full strength and the word knocks out to the
  // dark (markInk), so light type on a dark card still reads. Wipes in deep brand colours with an accent ring.
  const h6 = (x, f) => (hex6(x) ? x : f)
  const a1 = h6(acc, voidC), a2 = hex6(acc2) && acc2 !== acc ? acc2 : mixHex(a1, '#ffffff', 0.42) // a second colour, even for a one-accent brand
  const deep = `linear-gradient(160deg, ${mixHex(voidC, a1, 0.34)} 0%, ${mixHex(voidC, a2, 0.16)} 58%, ${voidC} 100%)`
  const loudGrads = brandGrads.length ? brandGrads : [
    `linear-gradient(150deg, ${a1} 0%, ${a2} 100%)`,
    `linear-gradient(210deg, ${a2} 0%, ${mixHex(a1, '#000000', 0.25)} 100%)`,
  ]
  const markInk = hex6(acc) && lum(acc) < 0.35 ? '#ffffff' : inkDark
  const xWipes = [[mixHex(voidC, a1, 0.4), a1, a2], [mixHex(voidC, a2, 0.4), a2, a1], [voidC, a1, a2]]
  fs.writeFileSync(path.join(ROOT, 'brand.js'), `// Generated by init.mjs from scan.json. Values marked ‹check› are inferred from the running app:
// confirm them against the theme file / logo the scan pointed to. Paths are relative to demo.html.
window.BRAND = {
  // Personality (references/direction.md): drives music and motion. Override single fields in
  // music / motion, e.g. music: { bpmFixed: 92 }, motion: { wipe: 'drop', frame: 'tilt' }.
  // finish: 'premium' (quiet void, glide cuts, sparse sound), 'lively' (ring wipes, gradients, full Foley) or
  // 'expressive' (maxx: loud on purpose, the whole toolkit; storytelling.md §12).
  direction: { archetype: ${J(SB.archetype || 'playful')}, finish: ${J(FINISH)}, seed: ${J(SB.product)}, music: {}, motion: {} },
  font: { family: ${J(c.headFont || 'Inter')}, src: ${J(fontSrc)}, weight: ${weight}, tracking: ${tracking} }, // ‹check›
  paper: ${J(paper)}, // ‹check› hook / end card ground (the app's page colour)
  ink: ${J(ink)},
  muted: ${J(muted)},
  marker: ${J(P ? accLift : X ? acc : mix(acc, 50))}, // ‹check› ${P ? 'the one loud colour: the key word on hook / end card, and the click ripple' : X ? 'the highlighter at full strength behind <mk> words, and the click ripple' : 'highlighter behind <mk> words, and the click ripple'}
${P ? `  void: ${J(voidC)}, // ‹check› the quiet ground: the app's own near-black. Colour lives on the UI, not here
  voidInk: ${J(voidInk)}, // type on the void
  emphasis: 'color', // the <mk> word turns the accent colour ('mark' = highlighter block)
` : X ? `  void: ${J(voidC)}, // ‹check› the app's own near-black: the base of the deep ground and of living (LYGIA) grounds
  voidInk: ${J(voidInk)}, // light type on the dark hook
  markInk: ${J(markInk)}, // the highlighted word knocks out to this as the block draws (≥3:1 on marker)
` : ''}  backgrounds: ${J(P ? [voidC, backgrounds[0]] : X ? [deep, ...loudGrads] : backgrounds, null, 2).replace(/\n/g, '\n  ')}, // ${P ? '[0] the void behind every scene · [1] the one flash (a card or a dark-UI beat), set bg: 1 on one scene at most' : X ? '[0] the deep brand ground (hook + quieter scenes) · [1] the loudest, on the differentiator · then the rest. Swap any for frag:<name> (a living LYGIA ground)' : brandGrads.length ? 'the brand’s own gradients' : '‹check› derived from the accent — prefer the brand’s own gradient if it has one'}
  grain: ${P ? 0.15 : 0.3},
  window: { radius: ${radius}, ground: ${J(paper)}${P ? `, edge: ${J(dark ? 'rgb(255 255 255 / 0.14)' : 'rgb(255 255 255 / 0.06)')}` : ''} },
  wipes: ${J(X ? xWipes : [[acc, acc2, mix(acc, 40)], [acc2, mix(acc, 60), acc], [mix(acc2, 50), acc, acc2]])},
  hookExit: ${J(X ? 'ghost' : 'blur')},${X ? ' // echoes in the brand colours glow on the dark hook as it leaves' : ''}
  ghosts: ${J([acc, acc2, mix(acc, 50)])},
  logo: ${J(logo)}, // ‹check› the real logo asset
  wordmark: ${J(SB.product)},
  sprites: {}, // the product's own illustrations, by name (scan listed candidates)
  caption: { style: ${J(P ? 'plain' : 'frost')}, size: 40, weight: ${Math.min(600, Math.max(500, weight))}, ink: ${J(P ? voidInk : dark ? '#f2f2f4' : '#1d1f23')}, chip: ${J(capChip)}, edge: ${J(dark ? 'rgb(255 255 255 / 0.12)' : 'rgb(255 255 255 / 0.65)')}, underline: ${J(P ? accLift : acc)}, sprite: false, sound: false },
  cursor: { fill: ${J(dark ? '#ffffff' : ink)}, stroke: ${J(dark ? '#000000' : '#ffffff')} },
}
`)
  notes.push(`brand.js: from ${SCAN ? 'scan.json' : 'defaults (no scan.json — run scan.mjs first)'}; logo ${logo ? logo.src : 'NOT found'}, font file ${fontSrc || 'none (uses installed font)'}`)
}

/* ------------------------------------------------------------ capture.mjs */
const stepJs = (st) => {
  const [k, ...a] = st
  switch (k) {
    case 'tap': return `await a.to(${J(a[0])}, 550, 0.25, 0.5); await a.wait(200); a.mark(${J(a[1] || 'press')}); await a.click(); await a.wait(1100)`
    case 'to': return `await a.to(${J(a[0])}, ${a[1] ?? 550}, ${a[2] ?? 0.25}, ${a[3] ?? 0.5})`
    case 'hover': return `await a.to(${J(a[0])}, 600, 0.5, 0.5); await a.wait(${a[1] ?? 900})`
    case 'click': return 'await a.click()'
    case 'type': return `await a.type(${J(a[0])}, ${a[1] ?? 14})`
    case 'press': return `await a.press(${J(a[0])})`
    case 'wait': return `await a.wait(${a[0]})`
    case 'scroll': return `await a.scroll(${J(a[0])}, ${a[1] ?? 1400})`
    case 'mark': return `a.mark(${J(a[0])})`
    case 'look': return `await a.mark(${J(a[1] || 'look')}, ${J(a[0])}) // where the payoff appears: the camera pans here`
    case 'goto': return `await a.p.goto(new URL(${J(a[0])}, C.url).href)`
    case 'js': return `await a.p.evaluate(() => { ${a[0]} })`
    default: throw new Error(`unknown step ${k}`)
  }
}
const maxZoom = Math.max(...SB.scenes.map((s) => s.zoom ?? MO.zoom))
if (writable('capture.mjs')) {
  const takes = SB.scenes.map((s) => {
    const steps = (s.steps || []).map((st) => '    ' + stepJs(st)).join('\n')
    return s.load
      ? `// ${s.id}: the page load plays inside the take
await rec.take(${J(s.id)},
  async (p) => { await seed(p); await p.goto('about:blank') },
  async (a) => {
    a.mark('load')
    await a.p.goto(go(${J(s.path || '/')}))
${steps || '    await a.wait(3400)'}
    await a.wait(1500) // tail: the scene trims what it doesn't need
  })`
      : `// ${s.id}
await rec.take(${J(s.id)},
  async (p, { settle }) => { await seed(p); await p.goto(go(${J(s.path || '/')})); await settle(2400) },
  async (a) => {
${steps || '    await a.wait(3000)'}
    await a.wait(1500) // tail
  })`
  }).join('\n\n')
  fs.writeFileSync(path.join(ROOT, 'capture.mjs'), `// Generated by init.mjs from storyboard.json — edit freely. One take per scene.
//   APP_URL=... node capture.mjs frames [take]      Durations are FILM ms.
import { createRecorder } from './capture-lib.mjs'

const rec = await createRecorder({
  url: process.env.APP_URL || ${J(SB.url || 'http://localhost:5173/')},
  out: process.argv[2] || 'frames',
  only: process.argv[3],
  vw: 1440, vh: 810, rate: 0.5,
  dpr: ${maxZoom > 1.6 || SB.mode === 'maxx' ? 3 : 2},
  scroller: ${J(SB.scroller ?? null)},
  hideCss: \`
    ::-webkit-scrollbar { display: none }
    body *:not(input):not(textarea) { user-select: none !important; -webkit-user-select: none !important }
    ${SB.hideCss || ''}\`,
})
const { C } = rec
const go = (p) => new URL(p, C.url).href

// Realistic, plentiful data — an empty or "Test 1" app is the fastest way to a weak film.
async function seed(p) {
  await p.goto(C.url)
  ${SB.seed ? `await p.evaluate(() => { ${SB.seed} })\n  await p.reload()` : '// TODO: store realistic records the way the app does (localStorage / IndexedDB / API), then reload'}
}

${takes}

await rec.close()
`)
  if (!SB.seed) notes.push('capture.mjs: no "seed" in storyboard — write seed() before capturing unless the app already shows rich data')
}

/* ------------------------------------------------------------ timeline.js */
if (writable('timeline.js')) {
  const src = fs.readFileSync(path.join(ROOT, 'timeline.js'), 'utf8')
  const tpl = fs.existsSync(path.join(ROOT, 'timeline.template.js')) ? fs.readFileSync(path.join(ROOT, 'timeline.template.js'), 'utf8') : src
  const di = tpl.indexOf('  // ---------------------------------------------------------------- derived')
  if (di < 0) throw new Error('timeline.js has no derived block to reuse')
  const derived = tpl.slice(di)
  if (src.startsWith('// @template')) fs.writeFileSync(path.join(ROOT, 'timeline.template.js'), src) // keep the derived block for re-runs
  const words = (h) => (h || '').replace(/<[^>]+>/g, '').trim().split(/\s+/).filter(Boolean).length
  // Expressive grounds: the first scene stays deep (out of the dark hook), the differentiator gets the loudest
  // ([1]), every other scene a loud brand ground of its own ([2], [3], …; demo.html wraps the index).
  let xk = 0
  const xbg = SB.scenes.map((s, i) => (s.lift ? 1 : i === 0 ? 0 : 2 + xk++))
  const clips = SB.scenes.map((s, i) => {
    const off = s.off ?? (s.load ? -0.4 : -0.3), speed = s.speed ?? (s.load ? 1 : MO.speed), z = s.zoom ?? MO.zoom
    const minLen = s.caption ? (words(s.caption) <= 4 ? 2.85 : 3.45) : 2.4
    const focus = s.focus || ((s.steps || []).some((st) => st[0] === 'tap') ? ((s.steps.find((st) => st[0] === 'tap')[2]) || 'press') : null)
    const cam = s.load
      ? `[[0, ${Math.min(z, 1.45)}, 0.34, 0.14], [0.7, ${Math.min(z, 1.45)}, 0.34, 0.14], [1.5, 1, 0.5, 0.5]]`
      : focus ? `push(${J(s.id)}, ${J(focus)}, ${z})` : `[[0, ${(z - 0.2).toFixed(2)}, 0.5, 0.42], [8, ${(z - 0.1).toFixed(2)}, 0.5, 0.42]]`
    const extra = ['wipe', 'wipeD', 'glideDir', 'bgMotion', 'frame', 'lift'].filter((k) => s[k] !== undefined).map((k) => `, ${k}: ${J(s[k])}`).join('')
    return `    { id: ${J(s.id)}, kind: 'clip', take: ${J(s.id)}, off: ${off}, speed: ${speed}, bg: ${s.bg ?? (FINISH === 'premium' ? 0 : FINISH === 'expressive' ? xbg[i] : i)}${s.load ? ', noCursor: true' : ''}${extra},
      len: ${s.len ?? `fit(${J(s.id)}, ${off}, ${speed}, ${minLen})`},
      cam: ${cam},${focus && !s.load ? `\n      wipeFrom: from(${J(s.id)}, ${J(focus)}),` : ''} },`
  })
  const H = SB.hook || { lines: [SB.product] }, E = SB.end || {}
  const caps = SB.scenes.filter((s) => s.caption).map((s) => `    [S.${s.id}[0] + 0.45, S.${s.id}[1] - 0.15, ${J(s.caption)}],`)
  const cues = SB.scenes.filter((s) => s.cue).map((s) => { const [m, kind, ...a] = s.cue; return `    M(${J(s.id)})[${J(m)}] != null && [film(${J(s.id)}, M(${J(s.id)})[${J(m)}]), ${J(kind)}${a.map((x) => ', ' + J(x)).join('')}],` })
  fs.writeFileSync(path.join(ROOT, 'timeline.js'), `// Generated by init.mjs from storyboard.json — the edit. Tune SCENES / CAPTIONS / CUES; bottom block is derived.
// Clip scene: take, off + l*speed = take sec, len (scene seconds, wipe to wipe), cam [[takeSec, zoom, fx, fy]…],
// bg, noCursor, wipeFrom [x,y], and per-scene overrides wipe / wipeD / bgMotion / frame. Hook: lines, sub, style.
window.TL = (() => {
  const M = (take) => (window.CLIPS[take] || { marks: {} }).marks
  const aim = (take, src) => {
    const T = window.CLIPS[take]
    if (!T) return [0.5, 0.5]
    const p = T.cursor.findLast((q) => q[0] <= src) || T.cursor[0]
    return p ? [+(p[1] / T.vw).toFixed(3), +(p[2] / T.vh).toFixed(3)] : [0.5, 0.5]
  }
  // Pace and camera from the archetype (${DIR.name}): longest scene ${MO.maxLen}s, settle ${MO.lead}s before a press.
  const P = { maxLen: ${MO.maxLen}, lead: ${MO.lead} }
  // Scene length: end ~1.1s after the screen last changes or the last mark (the payoff lands, no dead air), never past
  // what the take holds (a scene shows len + 0.2s of take), within [min, maxLen].
  // LIM[take] = [shortest, longest] the scene may be, for moving its cut onto the beat.
  const LIM = {}
  const fit = (take, off, speed, min) => {
    const T = window.CLIPS[take]
    if (!T) return 4
    const last = Math.max(T.frames.at(-1)[0], ...Object.values(T.marks)), end = T.end ?? last
    const want = Math.max(min, (last - off) / speed + 1.1), hold = Math.max(min, (end - off) / speed - 0.25)
    LIM[take] = [min, Math.min(hold, P.maxLen + 0.35)]
    return +Math.min(P.maxLen, want, hold).toFixed(2)
  }
  // One camera move per beat: wide, then push in to the cursor and settle before the moment, then hold.
  // If the take has a "look" spot (where the payoff appeared), hold on the press, then pan there at the same zoom.
  const push = (take, mark, z, look = 'look') => {
    const m = M(take)[mark]
    if (m == null) return [[0, z - 0.2, 0.5, 0.45]]
    const f = aim(take, m), t1 = Math.max(0.25, m - P.lead)
    const keys = [[0, 1, 0.5, 0.5], [Math.max(0, t1 - 0.75), 1, 0.5, 0.5], [t1, z, ...f]]
    const spot = (window.CLIPS[take].spots || {})[look], lt = M(take)[look]
    // Pan to the payoff at the same zoom, but never tighter than its measured box allows.
    const zl = spot ? Math.min(z, frameOn(spot)[0]) : z
    if (spot && lt != null) keys.push([Math.max(m + 0.45, lt - 0.55), zl, ...f], [Math.max(m + 1.0, lt), zl, spot[0], spot[1]], [lt + 30, zl, spot[0], spot[1]])
    else keys.push([m + 30, z, ...f])
    return keys
  }
  // Fit the camera to a measured subject (a.mark(label, sel) / a.frame(label, ...sels) in capture.mjs):
  // returns [zoom, fx, fy] with the whole box plus \`pad\` (fraction of the box) on screen, capped at maxZ.
  // Use it for every push-in on something the viewer must read: the subject is never cropped.
  function frameOn(spot, pad = 0.08, maxZ = 1.7) {
    if (!spot || spot.length < 4) return [maxZ, spot ? spot[0] : 0.5, spot ? spot[1] : 0.5]
    const [cx, cy, w, h] = spot
    return [+Math.max(1, Math.min(maxZ, 1 / (w * (1 + 2 * pad)), 1 / (h * (1 + 2 * pad)))).toFixed(3), cx, cy]
  }
  const spotOf = (take, label) => (window.CLIPS[take]?.spots || {})[label]
  const from = (take, mark) => { const f = aim(take, M(take)[mark] ?? 0); return [Math.round(160 + f[0] * 1600), Math.round(36 + f[1] * 900)] }

  // ---------------------------------------------------------------- SCENES
  const SCENES = [
    { id: 'hook', kind: 'hook', len: ${SB.hook?.len ?? MO.hookLen}, lines: ${J(H.lines)}${H.sub ? `, sub: ${J(H.sub)}` : ''}${H.style ? `, style: ${J(H.style)}` : ''}${H.ground ? `, ground: ${J(H.ground)}` : ''}${H.ink ? `, ink: ${J(H.ink)}` : ''}, sprites: ${J(H.sprites || [])} },
${clips.join('\n')}
    { id: 'end', kind: 'end', len: ${E.len ?? 3.6}, tagline: ${J(E.tagline || SB.product)}, small: ${J(E.small || '')}${E.ground ? `, ground: ${J(E.ground)}` : ''}${E.ink ? `, ink: ${J(E.ink)}` : ''} },
  ]
  // The music is in the film's tempo, so every cut lands on a beat (bars start at 0): each scene's end
  // moves to the nearest beat its limits allow; the cut into the lift scene prefers a downbeat.
  const BEAT = 60 / (typeof resolveDirection === 'function' && window.BRAND ? resolveDirection(window.BRAND).bpm : 120)
  // A grid point is used only within one beat of where the scene would end, so no scene stretches a bar.
  const onBeat = (from, len, lo, hi, grids) => {
    for (const g of grids) {
      const k = Math.round((from + len) / g)
      const c = [k, k - 1, k + 1].map((n) => n * g).filter((x) => x - from >= lo - 1e-6 && x - from <= hi + 1e-6 && Math.abs(x - from - len) <= BEAT + 1e-6)
      if (c.length) return c.sort((a, b) => Math.abs(a - from - len) - Math.abs(b - from - len))[0] - from
    }
    return len
  }
  let acc = 0
  SCENES.forEach((s, i) => {
    s.at = +acc.toFixed(3)
    const next = SCENES[i + 1]
    if (next) {
      const [lo, hi] = s.kind === 'hook' ? [1.7, 2.9] : LIM[s.take] || [s.len - 0.2, s.len + 0.2]
      s.len = onBeat(acc, s.len, lo, hi, next.lift ? [BEAT * 4, BEAT, BEAT / 2] : [BEAT, BEAT / 2])
    }
    acc += s.len
  })
  const END = +acc.toFixed(2)
  const S = Object.fromEntries(SCENES.map((s, i) => [s.id, [s.at, SCENES[i + 1]?.at ?? END]]))

  // ---------------------------------------------------------------- CAPTIONS
  // [from, to, html] — ≤6 words, one <mk>word</mk>. Default: from 0.45s after the wipe to 0.15s before the next.
  const CAPTIONS = (film) => [
${caps.join('\n')}
  ]

  // ---------------------------------------------------------------- SOUND CUES
  // [filmSec, kind, ...args]: 'ticks' (n, gap) · 'boing' (hz) · 'run' (notes, gap) · 'ding' (midi) · 'pop' (hz) · 'whoosh' (sec)
  const CUES = (film) => [
${cues.join('\n')}
  ].filter(Boolean)

${derived}`)
}
// Catch generator mistakes here, not as a blank page later.
for (const f of ['brand.js', 'timeline.js', 'capture.mjs']) {
  try { new Function(fs.readFileSync(path.join(ROOT, f), 'utf8').replace(/^import .*$/gm, '').replace(/\bawait\b/g, '')) } catch (e) { console.log(`! ${f} has a syntax error: ${e.message}`) }
}
for (const n of notes) console.log('· ' + n)
console.log('next: APP_URL=... node capture.mjs frames && node gen-clips.mjs && node stills.mjs stills --quick')
