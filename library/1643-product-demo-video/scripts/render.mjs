// Render the score, render every frame of demo.html at 1080p, and encode the MP4.
//   node render.mjs <out.mp4>
//   node render.mjs --score     only score.wav + timeline.json (for toolkit beats.py check), no frames
// Encodes with ffmpeg when it's installed, otherwise with the bundled AVFoundation encoder (macOS).
import fs from 'fs'
import path from 'path'
import { execFileSync, execSync } from 'child_process'
import { fileURLToPath, pathToFileURL } from 'url'
import { launch } from './pw.mjs'
import { post } from './post.mjs'

const ROOT = path.dirname(fileURLToPath(import.meta.url))
const SCORE_ONLY = process.argv.includes('--score')
const OUT = path.resolve(process.argv.filter((a) => !a.startsWith('--'))[2] || path.join(ROOT, 'demo.mp4'))
const FPS = +(process.env.FPS || 60)
const page = (f) => pathToFileURL(path.join(ROOT, f)).href
const b = await launch({ args: ['--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'] })

// Score
const ap = await b.newPage()
ap.on('console', (m) => m.text().startsWith('sfx:') && console.log(m.text()))
ap.on('pageerror', (e) => console.log('score error (check sfx/sfx.js):', String(e)))
await ap.goto(page('audio.html'))
const audio = await ap.evaluate(() => window.build())
const wav = path.join(ROOT, 'score.wav')
fs.writeFileSync(wav, Buffer.from(audio.b64, 'base64'))
console.log('score peak', audio.peak.toFixed(3), 'gain', audio.gain.toFixed(3))
// The edit's beats, for toolkit/beats.py check (film seconds).
const tl = await ap.evaluate(() => ({ END: TL.END, bpm: MUSIC.bpm, wipes: TL.wipes, clicks: TL.clicks, cues: TL.cues.map((c) => c.slice(0, 2)),
  captions: TL.captions.map((c) => c.slice(0, 2)), scenes: TL.scenes.map((s) => ({ id: s.id, kind: s.kind, at: s.at, to: s.to, lift: !!s.lift, wipe: s.wipe || resolveDirection(BRAND).motion.wipe })) }))
fs.writeFileSync(path.join(ROOT, 'timeline.json'), JSON.stringify(tl))
if (SCORE_ONLY) { await b.close(); console.log('wrote score.wav, timeline.json'); process.exit(0) }

// Frames
const p = await b.newPage({ viewport: { width: 1920, height: 1080 } })
const errs = []
p.on('pageerror', (e) => errs.push(String(e)))
p.on('console', (m) => m.type() === 'warning' && errs.push(m.text()))
await p.goto(page('demo.html'))
await p.evaluate(() => window.ready)
const END = await p.evaluate(() => window.END)
for (const w of await p.evaluate(() => window.lint())) console.log('  lint:', w)
const dir = path.join(ROOT, 'out')
fs.rmSync(dir, { recursive: true, force: true })
fs.mkdirSync(dir)
const n = Math.round(END * FPS)
const cdp = await p.context().newCDPSession(p)
const started = Date.now()
const lines = []
for (let f = 0; f < n; f++) {
  await p.evaluate((t) => window.render(t), f / FPS)
  const { data } = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 94, captureBeyondViewport: false })
  const file = path.join(dir, `${String(f).padStart(5, '0')}.jpg`)
  fs.writeFileSync(file, Buffer.from(data, 'base64'))
  lines.push(file)
  if (f % 240 === 0) console.log('frame', f, '/', n, ((Date.now() - started) / 1000).toFixed(0) + 's')
}
const scenes = await p.evaluate(() => TL.scenes.map((s) => ({ id: s.id, kind: s.kind, at: s.at, to: s.to })))
for (const w of await post(b, ROOT, lines.map((file, f) => ({ t: f / FPS, file })), scenes)) console.log('  ' + w)
fs.writeFileSync(path.join(ROOT, 'out.txt'), lines.join('\n') + '\n')
if (errs.length) console.log('page errors/warnings', errs)
await b.close()

// Encode
const has = (cmd) => { try { execSync(`command -v ${cmd}`, { stdio: 'ignore' }); return true } catch { return false } }
if (has('ffmpeg')) {
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, '%05d.jpg'), '-i', wav,
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], { stdio: 'inherit' })
  console.log('wrote', OUT)
} else if (process.platform === 'darwin') {
  const enc = path.join(ROOT, 'encode')
  if (!fs.existsSync(enc)) execFileSync('swiftc', ['-O', path.join(ROOT, 'encode.swift'), '-o', enc], { stdio: 'inherit' })
  console.log(execFileSync(enc, [path.join(ROOT, 'out.txt'), OUT, String(FPS), '1920', '1080', wav]).toString().trim())
} else {
  throw new Error('No encoder: install ffmpeg (frames are in out/, the score is score.wav).')
}
console.log('size', (fs.statSync(OUT).size / 1e6).toFixed(1) + ' MB', 'length', END + 's')
