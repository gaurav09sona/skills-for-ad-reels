// Review without rendering the whole film: chosen film times → JPEGs, a labelled contact sheet,
// and the lint / health / cadence report. Prints only what needs attention.
//   node stills.mjs <outDir>                    16 evenly spaced frames, full-size sheet
//   node stills.mjs <outDir> --quick            8 frames, small sheet (≈1k tokens to view)
//   node stills.mjs <outDir> --scene <id> [--n 6]   frames inside one scene only (after a fix)
//   node stills.mjs <outDir> 3.2 3.7 6.1        specific moments
//   add --verbose for per-scene cadence
import fs from 'fs'
import path from 'path'
import { fileURLToPath, pathToFileURL } from 'url'
import { launch } from './pw.mjs'
import { post } from './post.mjs'

const ROOT = path.dirname(fileURLToPath(import.meta.url))
const args = process.argv.slice(2)
const flag = (k) => { const i = args.indexOf(k); if (i < 0) return null; const v = args[i + 1]; args.splice(i, v && !v.startsWith('--') ? 2 : 1); return v && !v.startsWith('--') ? v : true }
const quick = !!flag('--quick'), verbose = !!flag('--verbose'), scene = flag('--scene'), nArg = flag('--n')
const [outArg, ...tArgs] = args
const out = path.resolve(outArg || path.join(ROOT, 'stills'))
fs.mkdirSync(out, { recursive: true })
for (const f of fs.readdirSync(out)) if (/^t[\d.]+\.jpg$|^sheet\.jpg$/.test(f)) fs.rmSync(path.join(out, f))
const b = await launch({ args: ['--allow-file-access-from-files'] })
const p = await b.newPage({ viewport: { width: 1920, height: 1080 } })
const problems = []
p.on('pageerror', (e) => problems.push('page error: ' + String(e)))
p.on('console', (m) => m.type() === 'warning' && problems.push('warning: ' + m.text()))
await p.goto(pathToFileURL(path.join(ROOT, 'demo.html')).href)
if (!(await p.evaluate(() => !!window.TL && !!window.render))) { console.log(['  ! demo.html did not load:', ...problems].join('\n  ')); process.exit(1) }
await p.evaluate(() => window.ready)
const END = await p.evaluate(() => window.END)
const scenes = await p.evaluate(() => TL.scenes.map((s) => ({ id: s.id, kind: s.kind, at: s.at, to: s.to })))
const sceneAt = (t) => [...scenes].reverse().find((s) => t >= s.at)?.id || ''
let ts
if (tArgs.length) ts = tArgs.map(Number)
else if (scene) {
  const s = scenes.find((x) => x.id === scene)
  if (!s) throw new Error(`no scene "${scene}" — scenes: ${scenes.map((x) => x.id).join(', ')}`)
  const n = +(nArg || 6), a = s.at + 0.35, z = Math.min(s.to - 0.65, END - 0.05)
  ts = Array.from({ length: n }, (_, i) => +(a + ((z - a) * i) / Math.max(1, n - 1)).toFixed(2))
} else {
  const n = +(nArg || (quick ? 8 : 16))
  ts = Array.from({ length: n }, (_, i) => +((END * (i + 0.5)) / n).toFixed(2))
}
const files = []
for (const t of ts) {
  await p.evaluate((t) => window.render(t), t)
  problems.push(...(await p.evaluate((t) => window.health(t), t)))
  const file = path.join(out, `t${t.toFixed(2)}.jpg`)
  await p.screenshot({ path: file, type: 'jpeg', quality: 82 })
  files.push([t, file])
}
problems.push(...(await post(b, ROOT, files.map(([t, file]) => ({ t, file })), scenes)))
// Contact sheet: 4 across, each frame labelled with its film time and scene.
const W = quick || scene ? 320 : 480, H = Math.round((W * 9) / 16)
const cells = files.map(([t, f]) => `<figure><img src="data:image/jpeg;base64,${fs.readFileSync(f).toString('base64')}"><figcaption>${t.toFixed(2)}s · ${sceneAt(t)}</figcaption></figure>`).join('')
const sheet = await b.newPage({ viewport: { width: W * 4 + 40, height: 200 } })
await sheet.setContent(`<style>body{margin:0;background:#111;display:grid;grid-template-columns:repeat(4,${W}px);gap:8px;padding:8px;font:600 ${W > 400 ? 18 : 14}px system-ui;color:#fff}
  figure{margin:0;position:relative}img{width:${W}px;height:${H}px;display:block}figcaption{position:absolute;left:5px;top:4px;background:#000a;padding:1px 6px;border-radius:4px}</style>${cells}`)
await sheet.waitForLoadState('load')
await sheet.screenshot({ path: path.join(out, 'sheet.jpg'), type: 'jpeg', quality: 80, fullPage: true })
console.log(`stills ${files.length} → ${path.join(out, 'sheet.jpg')}`)
const cad = await p.evaluate(() => window.cadence())
if (verbose) console.log('cadence', JSON.stringify(cad)) // still UI legitimately holds; freezes from a short take are in lint
const lint = await p.evaluate(() => window.lint())
const all = [...new Set([...problems, ...lint])]
console.log(all.length ? all.map((w) => '  ! ' + w).join('\n') : '  clean')
await b.close()
