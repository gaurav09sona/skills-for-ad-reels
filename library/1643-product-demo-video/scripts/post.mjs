// Post passes over finished frames (maxx toolkit, references/toolkit.md). Used by stills.mjs and
// render.mjs; does nothing when the film has no post.json. A pass is a pure function of film time,
// so stills and the render match frame for frame.
//
// post.json: { "passes": [ { "from": 0, "to": 2.3, "look": "#A13?track=0.2", "mix": 0.6, "fade": 0.3, "why": "…" },
//                          { "from": 9.1, "to": 9.9, "frag": "sweep", "mix": 1, "why": "…" } ] }
//   look  a vhs-productions shader stack (fx/vhs.js, from `toolkit.mjs vhs <film>`)
//   frag  a shader from fx/frags.js (`toolkit.mjs glsl <film>`), reading the frame as u_tex
//   mix   0–1 over the clean frame (default 1); fade = seconds of ramp at both ends (default 0.25)
import fs from 'fs'
import path from 'path'
import { pathToFileURL } from 'url'

const PAGE = `<!doctype html><html><body style="margin:0">
<script src="frag.js"></script><script src="fx/frags.js" onerror="window.FRAGS = {}"></script>
<script src="fx/vhs.js" onerror="window.VHS = null"></script>
<script>
const W = 1920, H = 1080
const mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c }
const out = mk(), src = mk(), octx = out.getContext('2d'), sctx = src.getContext('2d')
const looks = {}, frags = {}
const env = (t, p) => { const f = p.fade ?? 0.25; return f <= 0 ? 1 : Math.min(1, (t - p.from) / f, (p.to - t) / f) }
window.apply = async (b64, t, passes) => {
  const img = new Image(); img.src = 'data:image/jpeg;base64,' + b64; await img.decode()
  octx.globalAlpha = 1; octx.drawImage(img, 0, 0, W, H)
  for (const p of passes) {
    const k = (p.mix ?? 1) * Math.max(0, env(t, p))
    if (k <= 0) continue
    sctx.drawImage(out, 0, 0)
    let fx
    if (p.look) {
      if (!window.VHS) throw new Error('post: fx/vhs.js is missing. Fix: node toolkit.mjs vhs <film>')
      fx = (looks[p.look] ||= VHS.open(p.look, W, H)).at(t - p.from, src, src)
    } else fx = (frags[p.frag] ||= makeFrag(mk(), p.frag))(t - p.from, t, src)
    octx.globalAlpha = Math.min(1, k); octx.drawImage(fx, 0, 0, W, H)
  }
  return out.toDataURL('image/jpeg', 0.94).split(',')[1]
}
</script></body></html>`

// items: [{ t, file }] frames already written as JPEG; scenes: TL.scenes (for the budget warnings).
export async function post(browser, root, items, scenes = []) {
  const f = path.join(root, 'post.json')
  if (!fs.existsSync(f)) return []
  const passes = (JSON.parse(fs.readFileSync(f, 'utf8')).passes || []).filter((p) => p.look || p.frag)
  if (!passes.length) return []
  const warn = []
  // The budget follows the finish (toolkit.md): expressive allows two looks over ≤7 s, the others one over ≤3.5 s.
  const brand = fs.existsSync(path.join(root, 'brand.js')) ? fs.readFileSync(path.join(root, 'brand.js'), 'utf8') : ''
  const X = /finish:\s*['"]expressive['"]/.test(brand), maxLooks = X ? 2 : 1, maxSecs = X ? 7 : 3.5
  const looks = passes.filter((p) => p.look)
  const lookSecs = looks.reduce((a, p) => a + p.to - p.from, 0)
  if (new Set(looks.map((p) => p.look)).size > maxLooks) warn.push(`post: ${new Set(looks.map((p) => p.look)).size} vhs looks. Fix: ≤${maxLooks} per film (toolkit.md budget)`)
  if (lookSecs > maxSecs) warn.push(`post: vhs looks cover ${lookSecs.toFixed(1)}s. Fix: ≤${maxSecs}s, on cards or ${X ? 'two beats' : 'one beat'}`)
  for (const p of passes) for (const s of scenes) {
    if (s.kind === 'clip' && p.from < s.to - 0.6 && p.to > s.at + 0.6 && (p.mix ?? 1) > 0.5)
      warn.push(`post: ${p.look || p.frag} at mix ${p.mix ?? 1} over clip scene "${s.id}" hides the UI. Fix: mix ≤0.5 there, or move it to a card`)
  }
  fs.writeFileSync(path.join(root, 'post.html'), PAGE)
  const page = await browser.newPage({ viewport: { width: 64, height: 64 } })
  const errs = []
  page.on('pageerror', (e) => errs.push(String(e)))
  await page.goto(pathToFileURL(path.join(root, 'post.html')).href)
  let n = 0
  for (const { t, file } of items) {
    const on = passes.filter((p) => t >= p.from && t < p.to)
    if (!on.length) continue
    const b64 = await page.evaluate(([b, t, on]) => window.apply(b, t, on), [fs.readFileSync(file).toString('base64'), t, on])
    fs.writeFileSync(file, Buffer.from(b64, 'base64'))
    n++
  }
  await page.close()
  if (errs.length) throw new Error('post: ' + errs[0])
  console.log(`post: ${n} frames through ${passes.map((p) => p.look || 'frag:' + p.frag).join(', ')}`)
  return warn
}
