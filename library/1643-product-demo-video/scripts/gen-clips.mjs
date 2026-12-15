// frames/<take>/manifest.json → clips.js: per take, frames / cursor / marks on the take's own
// FILM clock (seconds since the take began, already corrected for the slow-motion rate).
//   node gen-clips.mjs [framesDir]
import fs from 'fs'
import path from 'path'
import { fileURLToPath } from 'url'

const ROOT = path.dirname(fileURLToPath(import.meta.url))
const FR = path.resolve(ROOT, process.argv[2] || 'frames')
const rel = path.relative(ROOT, FR).split(path.sep).join('/')
const out = {}
for (const name of fs.readdirSync(FR).sort()) {
  const mf = path.join(FR, name, 'manifest.json')
  if (!fs.existsSync(mf)) continue
  const m = JSON.parse(fs.readFileSync(mf))
  const s = (t) => +((t - m.t0) * m.rate).toFixed(4)
  out[name] = {
    dir: `${rel}/${name}`,
    vw: m.vw,
    vh: m.vh,
    end: m.t1 ? s(m.t1) : undefined, // where the take ends (still moments send no frames)
    frames: m.frames.map((f) => [s(f.t), f.file]),
    cursor: m.cursor
      .filter((c, i, a) => i === 0 || c.down !== a[i - 1].down || s(c.t) - s(a[i - 1].t) > 0.008)
      .map((c) => [s(c.t), +c.x.toFixed(1), +c.y.toFixed(1), c.down ? 1 : 0]),
    marks: Object.fromEntries(m.marks.map((k) => [k.label, s(k.t)])),
    // spot = [cx, cy] or, when the mark measured a box, [cx, cy, w, h] — all fractions of the app frame.
    spots: Object.fromEntries(m.marks.filter((k) => k.x != null).map((k) => [k.label, [+(k.x / m.vw).toFixed(4), +(k.y / m.vh).toFixed(4), ...(k.w != null ? [+(k.w / m.vw).toFixed(4), +(k.h / m.vh).toFixed(4)] : [])]])),
  }
}
fs.writeFileSync(path.join(ROOT, 'clips.js'), 'window.CLIPS = ' + JSON.stringify(out) + '\n')
for (const [k, v] of Object.entries(out)) {
  const presses = v.cursor.filter((c, i, a) => c[3] && !(a[i - 1] || [])[3]).map((c) => c[0])
  console.log(`${k}: ${v.end}s, last change ${v.frames.at(-1)?.[0]}s, marks ${Object.entries(v.marks).map(([a, t]) => `${a}@${t.toFixed(2)}`).join(' ') || '-'}, presses ${presses.map((t) => t.toFixed(2)).join(' ') || '-'}`)
}
