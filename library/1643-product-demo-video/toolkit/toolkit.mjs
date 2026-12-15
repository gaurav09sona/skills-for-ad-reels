// The maxx toolkit (references/toolkit.md): four outside libraries, fetched once into a cache, and
// brought into a film only through these commands. Every command prints a few lines, never a dump.
//
//   node toolkit.mjs setup <shotcraft|librosa|lygia|vhs|all>   fetch/build once (cache: ~/.cache/product-demo-video)
//   node toolkit.mjs shots [words…] [--cat <category>]         video-shotcraft recipe cards, one line each
//   node toolkit.mjs card <name>                               one card in full (the only way to read one)
//   node toolkit.mjs looks [words…]                            vhs-productions looks usable on film frames
//   node toolkit.mjs vhs <film>                                copy the look engine into <film>/fx/vhs.js
//   node toolkit.mjs glsl <film> [--licence noncommercial|patron|trial]
//                                                              <film>/fx/*.frag → fx/frags.js, LYGIA includes resolved
//   node toolkit.mjs beats <args…>                             toolkit/beats.py in the librosa venv
//   node toolkit.mjs sfx find <role> [words…]                  Lots of Sounds samples for a score role
//   node toolkit.mjs sfx take <film> <role> <id>               fetch, trim, level → <film>/sfx/sfx.js
//   node toolkit.mjs sfx drop <film> <role>                    back to the built-in synth for that role
//
// Each command that brings something into a film records the library's commit in <film>/toolkit.lock.json.
import fs from 'fs'
import os from 'os'
import path from 'path'
import { execFileSync } from 'child_process'
import { fileURLToPath, pathToFileURL } from 'url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const CACHE = process.env.PDV_CACHE || path.join(os.homedir(), '.cache', 'product-demo-video')
const LIBS = {
  shotcraft: { repo: 'https://github.com/Vincentwei1021/video-shotcraft.git', dir: 'video-shotcraft', sparse: ['references', 'gallery/api'], licence: 'Apache-2.0' },
  lygia: { repo: 'https://github.com/patriciogonzalezvivo/lygia.git', dir: 'lygia', licence: 'Prosperity 3.0.0 / Patron (lygia.xyz/license)' },
  vhs: { repo: 'https://github.com/dmitrykurash/vhs-productions.git', dir: 'vhs-productions', licence: 'MIT' },
}
// Lots of Sounds (github.com/lotsofsounds/free-sound-effects-api): the no-key sample set is CC0;
// with LOS_API_KEY set, search uses the full catalogue (its own licence terms: lotsofsounds.com/license).
const LOS = 'https://api.lotsofsounds.com/api/v1/sounds'
const SFX = { // role: [default search, longest useful length in s]
  click: ['button click ui', 0.25], tick: ['soft tick ui', 0.15], pop: ['pop bubble ui', 0.35],
  ding: ['notification chime success', 1.5], boing: ['boing spring cartoon', 0.8],
  whoosh: ['whoosh swoosh transition', 1.0], sweep: ['riser sweep short', 0.6], run: ['shuffle riffle cards', 1.2],
}
const VENV = path.join(CACHE, 'py')
const PY = path.join(VENV, 'bin', 'python')
const run = (cmd, args, opts = {}) => execFileSync(cmd, args, { stdio: ['ignore', 'pipe', 'pipe'], encoding: 'utf8', ...opts })
const dirOf = (lib) => path.join(CACHE, LIBS[lib].dir)
const sha = (lib) => run('git', ['-C', dirOf(lib), 'rev-parse', '--short', 'HEAD']).trim()
const need = (lib) => { if (!fs.existsSync(dirOf(lib))) die(`${lib} is not set up. Fix: node toolkit.mjs setup ${lib}`) }
const die = (m) => { console.error('toolkit: ' + m); process.exit(1) }
const cut = (s, n) => { s = String(s || '').replace(/\s+/g, ' ').trim(); return s.length > n ? s.slice(0, n - 1) + '…' : s }
const lock = (film, lib, extra = {}) => {
  const f = path.join(film, 'toolkit.lock.json')
  const L = fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : {}
  L[lib] = { ...(L[lib] || {}), ...extra, commit: sha(lib), licence: LIBS[lib].licence }
  fs.writeFileSync(f, JSON.stringify(L, null, 2) + '\n')
  return L[lib]
}

function clone(lib) {
  const L = LIBS[lib], d = dirOf(lib)
  if (fs.existsSync(d)) return console.log(`${lib}: cached at ${sha(lib)}`)
  fs.mkdirSync(CACHE, { recursive: true })
  if (L.sparse) {
    run('git', ['clone', '-q', '--depth', '1', '--filter=blob:none', '--sparse', L.repo, d])
    run('git', ['-C', d, 'sparse-checkout', 'set', ...L.sparse])
  } else run('git', ['clone', '-q', '--depth', '1', L.repo, d])
  console.log(`${lib}: cloned ${sha(lib)} (${L.licence})`)
}

async function setupVhs() {
  clone('vhs')
  const d = dirOf('vhs'), deps = path.join(CACHE, 'vhs-deps'), out = path.join(d, '_pdv', 'vhs.js')
  if (!fs.existsSync(path.join(deps, 'node_modules', 'esbuild'))) {
    fs.mkdirSync(deps, { recursive: true })
    if (!fs.existsSync(path.join(deps, 'package.json'))) fs.writeFileSync(path.join(deps, 'package.json'), '{"private":true}\n')
    // The engine imports Easing/interpolate from remotion (which needs react); nothing else of the app.
    run('npm', ['i', '--silent', '--no-audit', '--no-fund', 'remotion@4.0.545', 'react@19', 'react-dom@19', 'esbuild@0.25'], { cwd: deps })
  }
  fs.copyFileSync(path.join(HERE, 'vhs-entry.ts'), path.join(d, '_pdv-entry.ts'))
  run(path.join(deps, 'node_modules', '.bin', 'esbuild'), ['_pdv-entry.ts', '--bundle', '--format=iife', '--minify',
    '--define:process.env.NODE_ENV="production"', `--outfile=${out}`, '--log-level=error'], { cwd: d, env: { ...process.env, NODE_PATH: path.join(deps, 'node_modules') } })
  // Which looks work on film frames here (no browser filters, transitions or rooms): tried once, kept.
  const { launch } = await import(pathToFileURL(path.join(HERE, '..', 'scripts', 'pw.mjs')).href)
  fs.writeFileSync(path.join(d, '_pdv', 'probe.html'), '<!doctype html><script src="vhs.js"></script>')
  const b = await launch({ args: ['--allow-file-access-from-files'] })
  const p = await b.newPage()
  await p.goto(pathToFileURL(path.join(d, '_pdv', 'probe.html')).href)
  const usable = await p.evaluate(() => {
    const c = document.createElement('canvas'); c.width = 320; c.height = 180; c.getContext('2d').fillRect(0, 0, 320, 180)
    return VHS.looks.filter((m) => { try { VHS.open('#' + m.id, 320, 180).at(0.5, c, c); return true } catch { return false } }).map((m) => m.id)
  })
  await b.close()
  fs.writeFileSync(path.join(d, '_pdv', 'usable.json'), JSON.stringify(usable))
  console.log(`vhs: engine built (${(fs.statSync(out).size / 1e3).toFixed(0)} kB), ${usable.length} looks usable on film frames`)
}

function setupLibrosa() {
  if (!fs.existsSync(PY)) run('python3', ['-m', 'venv', VENV])
  try { run(PY, ['-I', '-c', 'import librosa, scipy']) } catch {
    console.log('librosa: installing into the cache venv (one time, ~1 min)…')
    run(PY, ['-m', 'pip', 'install', '-q', '--disable-pip-version-check', 'librosa>=0.10,<0.12', 'scipy'], { stdio: 'inherit' })
  }
  console.log('librosa: ' + run(PY, ['-I', '-c', 'import librosa; print(librosa.__version__)']).trim())
}

function shots(args) {
  need('shotcraft')
  const i = args.indexOf('--cat'), cat = i >= 0 ? args.splice(i, 2)[1] : null
  const lib = JSON.parse(fs.readFileSync(path.join(dirOf('shotcraft'), 'gallery', 'api', 'library.json'), 'utf8'))
  const words = args.map((w) => w.toLowerCase())
  const rows = lib.cards.filter((c) => (!cat || c.category === cat) && words.every((w) => JSON.stringify([c.name, c.summary, c.use, c.category]).toLowerCase().includes(w)))
  if (!cat && !words.length) {
    const n = {}; lib.cards.forEach((c) => (n[c.category] = (n[c.category] || 0) + 1))
    return console.log(`${lib.cards.length} cards. Categories: ${Object.entries(n).map(([k, v]) => `${k} ${v}`).join(' · ')}\nList one: shots --cat <category> [words]`)
  }
  for (const c of rows) console.log(`${c.name} · ${c.category} · ${cut(c.duration, 22)} · ${cut(c.energy, 14)} | ${cut(c.summary, 90)}`)
  console.log(`${rows.length} cards. Read one: card <name>`)
}

function card(name) {
  need('shotcraft')
  const lib = JSON.parse(fs.readFileSync(path.join(dirOf('shotcraft'), 'gallery', 'api', 'library.json'), 'utf8'))
  const c = lib.cards.find((x) => x.name === name)
  if (!c) die(`no card "${name}". Fix: shots <words>`)
  console.log(fs.readFileSync(path.join(dirOf('shotcraft'), c.source), 'utf8').trim())
  console.log(`\n(${LIBS.shotcraft.licence}; take the timing and choreography, re-implement in demo.html as a pure function of t)`)
}

function looks(args) {
  need('vhs')
  const d = dirOf('vhs'), u = path.join(d, '_pdv', 'usable.json')
  if (!fs.existsSync(u)) die('the vhs engine is not built. Fix: node toolkit.mjs setup vhs')
  const ok = new Set(JSON.parse(fs.readFileSync(u, 'utf8')))
  const all = JSON.parse(fs.readFileSync(path.join(d, 'docs', 'filters.json'), 'utf8')).filters
  const words = args.map((w) => w.toLowerCase())
  const rows = all.filter((f) => ok.has(f.id) && words.every((w) => JSON.stringify([f.id, f.name, f.group, f.about]).toLowerCase().includes(w)))
  for (const f of rows) console.log(`${f.id} ${f.name} · ${cut(f.group, 24)} | ${cut(f.about, 100)}${f.usedIn ? ` [used: ${cut(f.usedIn, 40)}]` : ''}`)
  console.log(`${rows.length} of ${all.length} looks. Settings: ${path.join(d, 'docs', 'filters.md')} (grep the id). Address: #A13+C05?A13.track=0.3`)
}

function vhs(film) {
  need('vhs')
  const src = path.join(dirOf('vhs'), '_pdv', 'vhs.js')
  if (!fs.existsSync(src)) die('the vhs engine is not built. Fix: node toolkit.mjs setup vhs')
  fs.mkdirSync(path.join(film, 'fx'), { recursive: true })
  fs.writeFileSync(path.join(film, 'fx', 'vhs.js'), `/* vhs-productions engine ${sha('vhs')} — MIT © 2026 Dmitry Kurash, github.com/dmitrykurash/vhs-productions */\n` + fs.readFileSync(src, 'utf8'))
  lock(film, 'vhs')
  console.log(`vhs: fx/vhs.js (${sha('vhs')}). Add passes to post.json; check with stills.mjs --scene`)
}

function glsl(film, args) {
  const dir = path.join(film, 'fx')
  const files = fs.existsSync(dir) ? fs.readdirSync(dir).filter((f) => f.endsWith('.frag')) : []
  if (!files.length) die(`no ${dir}/*.frag. Write one first (toolkit.md, "LYGIA")`)
  const i = args.indexOf('--licence'), licence = i >= 0 ? args[i + 1] : null
  const lygiaRoot = dirOf('lygia')
  let usedLygia = false
  const resolve = (file, seen, from) => fs.readFileSync(file, 'utf8').split('\n').map((line) => {
    const m = /^\s*#include\s+["<]([^">]+)[">]/.exec(line)
    if (!m) return line
    const p = m[1].startsWith('lygia/') ? path.join(lygiaRoot, m[1].slice(6)) : path.resolve(path.dirname(file), m[1])
    if (p.startsWith(lygiaRoot)) { usedLygia = true; need('lygia') }
    if (!fs.existsSync(p)) die(`${path.basename(from)}: cannot find include ${m[1]}`)
    if (seen.has(p)) return ''
    seen.add(p)
    return resolve(p, seen, from)
  }).join('\n')
  const out = {}
  for (const f of files) {
    const file = path.join(dir, f), text = fs.readFileSync(file, 'utf8')
    const colors = (/\/\/\s*colors:\s*(.+)/.exec(text)?.[1] || '').match(/#[\da-f]{6}/gi) || []
    out[f.replace(/\.frag$/, '')] = { colors, src: resolve(file, new Set(), file) }
  }
  if (usedLygia) {
    const prev = fs.existsSync(path.join(film, 'toolkit.lock.json')) ? JSON.parse(fs.readFileSync(path.join(film, 'toolkit.lock.json'), 'utf8')).lygia?.use : null
    const use = licence || prev
    if (!['noncommercial', 'patron', 'trial'].includes(use))
      die('LYGIA is free only for noncommercial use (Prosperity 3.0.0; a 30-day commercial trial; otherwise a Patron licence).\n' +
        'Ask the user which applies, then re-run with --licence noncommercial|patron|trial. If none, write the shader without LYGIA includes.')
    lock(film, 'lygia', { use })
  }
  const head = usedLygia ? `/* Contains LYGIA ${sha('lygia')} © Patricio Gonzalez Vivo, github.com/patriciogonzalezvivo/lygia — Prosperity License 3.0.0 / Patron License (lygia.xyz/license) */\n` : ''
  fs.writeFileSync(path.join(dir, 'frags.js'), `${head}window.FRAGS = ${JSON.stringify(out, null, 1)}\n`)
  console.log(`glsl: ${Object.keys(out).join(', ')} → fx/frags.js${usedLygia ? ` (LYGIA ${sha('lygia')}, ${licence || 'licence on file'})` : ''}`)
}

async function los(url) {
  const key = process.env.LOS_API_KEY
  const r = await fetch(url, { headers: key ? { 'x-api-key': key } : {} })
  if (!r.ok) die(`Lots of Sounds: HTTP ${r.status} for ${url.replace(/\?.*/, '')}`)
  return r.json()
}

async function sfx([sub, ...a]) {
  if (sub === 'find') {
    const [role, ...words] = a
    if (!SFX[role]) die(`role must be one of ${Object.keys(SFX).join(', ')}`)
    const q = words.length ? words.join(' ') : SFX[role][0], full = !!process.env.LOS_API_KEY
    const qs = new URLSearchParams({ q, limit: full ? '20' : '12', ...(full ? { max_duration: String(Math.max(1, SFX[role][1] * 3)) } : {}) })
    const { data = [] } = await los(`${LOS}${full ? '' : '/sample'}?${qs}`)
    for (const x of data) console.log(`${x.id} | ${cut(x.name, 40)} | ${x.duration.toFixed(2)}s${x.duration > SFX[role][1] * 3 ? ' (long: trimmed to ' + SFX[role][1] + 's)' : ''} | ${cut((x.tags || []).join(','), 50)}`)
    console.log(`${data.length} for "${q}" (${full ? 'full catalogue' : 'free CC0 samples'}). Take one: sfx take <film> ${role} <id>`)
  } else if (sub === 'take') {
    const [filmArg, role, id] = a, film = path.resolve(filmArg)
    if (!SFX[role] || !id) die('usage: sfx take <film> <role> <id>')
    if (!fs.existsSync(PY)) die('librosa is not set up (it trims and levels the sound). Fix: node toolkit.mjs setup librosa')
    const dl = path.join(CACHE, 'sfx'); fs.mkdirSync(dl, { recursive: true })
    const mp3 = path.join(dl, id + '.mp3')
    const full = !!process.env.LOS_API_KEY && !id.startsWith('fs-')
    const meta = full ? (await los(`${LOS}/${id}`)).data : null
    if (!fs.existsSync(mp3)) {
      const { data } = await los(`${LOS}${full ? '' : '/sample'}/${id}/stream`)
      const r = await fetch(data.stream_url)
      if (!r.ok) die(`download failed: HTTP ${r.status}`)
      fs.writeFileSync(mp3, Buffer.from(await r.arrayBuffer()))
      fs.writeFileSync(mp3 + '.json', JSON.stringify({ id, name: data.name || meta?.name }))
    }
    const dir = path.join(film, 'sfx'); fs.mkdirSync(dir, { recursive: true })
    const info = JSON.parse(run(PY, ['-I', path.join(HERE, 'beats.py'), 'prep', mp3, path.join(dir, role + '.wav'), String(SFX[role][1])]))
    const cf = path.join(dir, 'credits.json'), C = fs.existsSync(cf) ? JSON.parse(fs.readFileSync(cf, 'utf8')) : {}
    const name = JSON.parse(fs.readFileSync(mp3 + '.json', 'utf8')).name
    C[role] = { id, name, ...info, licence: full ? 'Lots of Sounds licence (lotsofsounds.com/license)' : 'CC0 (Lots of Sounds free sample)', source: 'lotsofsounds.com' }
    fs.writeFileSync(cf, JSON.stringify(C, null, 2) + '\n')
    writeSfx(dir, C)
    // The role budget follows the film's finish (toolkit.md): premium 3, lively 4, expressive all of them.
    const fin = ((fs.existsSync(path.join(film, 'brand.js')) ? fs.readFileSync(path.join(film, 'brand.js'), 'utf8') : '').match(/finish:\s*['"](\w+)['"]/) || [])[1] || 'premium'
    const budget = { premium: 3, lively: 4, expressive: Object.keys(SFX).length }[fin] ?? 3
    console.log(`sfx: ${role} = ${id} "${name}" (${info.dur}s, hit at ${info.hit}s) → sfx/sfx.js${Object.keys(C).length > budget ? `. Warning: ${Object.keys(C).length} roles replaced; the ${fin} budget is ${budget} (toolkit.md)` : ''}${fin === 'premium' && role === 'whoosh' ? '. Note: premium glide cuts are silent, so a whoosh only plays on a non-glide cut' : ''}`)
  } else if (sub === 'drop') {
    const dir = path.join(path.resolve(a[0]), 'sfx'), cf = path.join(dir, 'credits.json')
    const C = fs.existsSync(cf) ? JSON.parse(fs.readFileSync(cf, 'utf8')) : {}
    delete C[a[1]]; fs.rmSync(path.join(dir, a[1] + '.wav'), { force: true })
    fs.writeFileSync(cf, JSON.stringify(C, null, 2) + '\n'); writeSfx(dir, C)
    console.log(`sfx: ${a[1]} back to the built-in synth`)
  } else die('usage: sfx find|take|drop …')
}

// audio.html reads window.SFX_DATA (a script, since file:// fetches are unreliable in headless Chrome).
function writeSfx(dir, C) {
  const data = Object.fromEntries(Object.entries(C).map(([role, c]) => [role, { wav: fs.readFileSync(path.join(dir, role + '.wav')).toString('base64'), hit: c.hit }]))
  fs.writeFileSync(path.join(dir, 'sfx.js'), `/* Sound effects from Lots of Sounds — see credits.json */\nwindow.SFX_DATA = ${JSON.stringify(data)}\n`)
}

const [cmd, ...args] = process.argv.slice(2)
if (cmd === 'setup') {
  const want = args[0] === 'all' || !args.length ? ['shotcraft', 'librosa', 'lygia', 'vhs'] : args
  for (const lib of want) {
    if (lib === 'librosa') setupLibrosa()
    else if (lib === 'vhs') await setupVhs()
    else if (LIBS[lib]) clone(lib)
    else die(`unknown library "${lib}"`)
  }
} else if (cmd === 'shots') shots(args)
else if (cmd === 'card') card(args[0])
else if (cmd === 'looks') looks(args)
else if (cmd === 'vhs') vhs(path.resolve(args[0] || '.'))
else if (cmd === 'glsl') glsl(path.resolve(args[0] && !args[0].startsWith('--') ? args[0] : '.'), args)
else if (cmd === 'sfx') await sfx(args)
else if (cmd === 'beats') {
  if (!fs.existsSync(PY)) die('librosa is not set up. Fix: node toolkit.mjs setup librosa')
  try { process.stdout.write(run(PY, ['-I', path.join(HERE, 'beats.py'), ...args])) } catch (e) { die((e.stderr || e.message).trim().split('\n').slice(-3).join('\n')) }
} else console.log(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').filter((l) => l.startsWith('//')).slice(0, 18).join('\n'))
