// Records real takes of a web app for the compositor: CDP screencast frames with timestamps,
// a log of the scripted cursor, and named marks. Records in slow motion (see references/capture.md).
// Don't edit per project: write the takes in capture.mjs.
import fs from 'fs'
import path from 'path'
import { launch } from './pw.mjs'

const ease = (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2)

export async function createRecorder(cfg) {
  const C = {
    url: 'http://localhost:5173/',
    out: 'frames',
    only: null,
    vw: 1440, vh: 810, // 16:9, the shape of the film's window
    dpr: 2, // 2 keeps text crisp up to ~1.7x camera zoom; use 3 for deeper push-ins
    rate: 0.5, // the page's clock speed during a take; film plays back at 1/rate
    quality: 92,
    scroller: null, // CSS selector of the scrolling pane, or null for the page itself
    hideCss: '',
    ...cfg,
  }
  const F = 1 / C.rate
  const browser = await launch()
  const now = () => Date.now() / 1000

  async function take(name, prepare, act) {
    if (C.only && C.only !== name) return
    const dir = path.join(C.out, name)
    fs.rmSync(dir, { recursive: true, force: true })
    fs.mkdirSync(dir, { recursive: true })
    const ctx = await browser.newContext({ viewport: { width: C.vw, height: C.vh }, deviceScaleFactor: C.dpr })
    if (C.hideCss) {
      await ctx.addInitScript((css) => {
        const add = () => { const s = document.createElement('style'); s.textContent = css; document.head.appendChild(s) }
        if (document.head) add(); else document.addEventListener('DOMContentLoaded', add)
      }, C.hideCss)
    }
    // Slow the page's JS clock. rAF timestamps, CSS animations, transitions, WAAPI and View
    // Transitions are slowed by CDP Animation.setPlaybackRate below — don't also patch rAF,
    // or JS-driven motion runs at rate² and stalls.
    await ctx.addInitScript((R) => {
      const rn = performance.now.bind(performance), rd = Date.now
      const p0 = rn(), d0 = rd()
      performance.now = () => p0 + (rn() - p0) * R
      Date.now = () => d0 + (rd() - d0) * R
      const st = window.setTimeout.bind(window), si = window.setInterval.bind(window)
      window.setTimeout = (f, d, ...a) => st(f, (d || 0) / R, ...a)
      window.setInterval = (f, d, ...a) => si(f, (d || 0) / R, ...a)
    }, C.rate)
    const p = await ctx.newPage()
    const errs = []
    p.on('pageerror', (e) => errs.push(String(e)))
    const cdp = await ctx.newCDPSession(p)
    const slow = () => cdp.send('Animation.setPlaybackRate', { playbackRate: C.rate }).catch(() => {})
    await cdp.send('Animation.enable')
    await slow()
    p.on('domcontentloaded', slow) // navigations reset it

    await prepare(p, { F, C, settle: (ms) => p.waitForTimeout(ms * F) })

    const frames = []
    let n = 0
    cdp.on('Page.screencastFrame', async (f) => {
      const file = `${String(n++).padStart(5, '0')}.jpg`
      fs.writeFileSync(path.join(dir, file), Buffer.from(f.data, 'base64'))
      frames.push({ file, t: f.metadata.timestamp })
      await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {})
    })

    const cursor = [], marks = []
    let pos = { x: C.vw * 0.62, y: C.vh * 0.62 }
    let down = false
    const log = () => cursor.push({ t: now(), x: pos.x, y: pos.y, down })
    const loc = (target) => (typeof target === 'string' ? p.locator(target).first() : target)

    // Every duration below is in FILM milliseconds — what the viewer will see.
    const api = {
      p, F, C,
      // A named moment. With a target, also records where it is, so the camera can find the payoff.
      mark: async (label, target) => {
        const m = { t: now(), label }
        marks.push(m)
        // With a target, also record its whole box (not just the centre), so crops and push-ins can
        // be fitted to the real component instead of guessed (see timeline.js frameOn / fitCrop).
        if (target) { const bb = await loc(target).boundingBox().catch(() => null); if (bb) Object.assign(m, { x: bb.x + bb.width / 2, y: bb.y + bb.height / 2, w: bb.width, h: bb.height }) }
      },
      // Record the union box of several elements as one subject, e.g. the button pressed AND the
      // place its result lands: a.frame('subject', '.record.selected', '.cassette'). Use it for every
      // crop or push-in so the whole subject (text, controls, the moving payoff) stays in frame.
      frame: async (label, ...targets) => {
        const boxes = (await Promise.all(targets.map((t) => loc(t).boundingBox().catch(() => null)))).filter(Boolean)
        if (!boxes.length) throw new Error(`frame "${label}": none of ${targets.join(', ')} is on screen`)
        const x0 = Math.min(...boxes.map((b) => b.x)), y0 = Math.min(...boxes.map((b) => b.y))
        const x1 = Math.max(...boxes.map((b) => b.x + b.width)), y1 = Math.max(...boxes.map((b) => b.y + b.height))
        marks.push({ t: now(), label, x: (x0 + x1) / 2, y: (y0 + y1) / 2, w: x1 - x0, h: y1 - y0 })
      },
      wait: async (ms) => {
        const end = Date.now() + ms * F
        while (Date.now() < end) { log(); await p.waitForTimeout(16) }
      },
      glide: async (x, y, ms = 500) => {
        const from = { ...pos }, start = Date.now(), dur = ms * F
        for (;;) {
          const k = Math.min(1, (Date.now() - start) / dur), e = ease(k)
          pos = { x: from.x + (x - from.x) * e, y: from.y + (y - from.y) * e }
          await p.mouse.move(pos.x, pos.y)
          log()
          if (k >= 1) break
          await p.waitForTimeout(12)
        }
      },
      // Glide to an element. dx/dy pick the spot inside it (0..1) — aim at an icon or edge,
      // not the middle of the label, so the cursor doesn't cover the words being clicked.
      to: async (target, ms = 500, dx = 0.5, dy = 0.5) => {
        const bb = await loc(target).boundingBox()
        if (!bb) throw new Error(`not on screen: ${target}`)
        await api.glide(bb.x + bb.width * dx, bb.y + bb.height * dy, ms)
      },
      click: async () => {
        down = true; log(); await p.mouse.down(); await api.wait(80)
        down = false; await p.mouse.up(); log()
      },
      type: async (text, cps = 14) => {
        for (const ch of text) { await p.keyboard.type(ch); await api.wait(1000 / cps) }
      },
      press: async (key) => { await p.keyboard.press(key); await api.wait(60) },
      // Eased programmatic scroll, driven by the page's (slowed) clock, so scroll-linked
      // animation sees a real, smooth scroll. `to` is px or 'max'.
      scroll: async (to, ms) => {
        await Promise.all([
          p.evaluate(({ to, ms, sel }) => new Promise((res) => {
            const el = sel ? document.querySelector(sel) : (document.scrollingElement || document.documentElement)
            const from = el.scrollTop
            const target = to === 'max' ? el.scrollHeight - el.clientHeight : to
            const t0 = performance.now()
            const e = (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2)
            const step = () => {
              const k = Math.min(1, (performance.now() - t0) / ms)
              el.scrollTop = from + (target - from) * e(k)
              k < 1 ? requestAnimationFrame(step) : res()
            }
            requestAnimationFrame(step)
          }), { to, ms, sel: C.scroller }),
          api.wait(ms),
        ])
      },
    }

    await p.mouse.move(pos.x, pos.y)
    await cdp.send('Page.startScreencast', { format: 'jpeg', quality: C.quality, everyNthFrame: 1, maxWidth: C.vw * C.dpr, maxHeight: C.vh * C.dpr })
    await api.wait(120)
    const t0 = now()
    await act(api)
    const t1 = now()
    await cdp.send('Page.stopScreencast')
    await p.waitForTimeout(300)
    // The screencast only sends a frame when the screen changes, so a still moment has no
    // frames; t1 records where the take really ends (the compositor holds the last frame).
    fs.writeFileSync(path.join(dir, 'manifest.json'), JSON.stringify({ t0, t1, frames, cursor, marks, vw: C.vw, vh: C.vh, rate: C.rate }, null, 1))
    // Frame rate while things move: median gap between frames, ignoring still stretches.
    const gaps = frames.slice(1).map((f, i) => f.t - frames[i].t).filter((g) => g < 0.1).sort((a, b) => a - b)
    const filmFps = gaps.length ? 1 / (gaps[gaps.length >> 1] * C.rate) : 0
    console.log(
      name, 'frames', frames.length, 'film secs', ((t1 - t0) * C.rate).toFixed(2), 'film fps in motion', filmFps.toFixed(0),
      'marks', marks.map((m) => `${m.label}@${((m.t - t0) * C.rate).toFixed(2)}`).join(' ') || '-',
      errs.length ? `ERRORS ${JSON.stringify(errs)}` : 'no errors',
    )
    if (filmFps && filmFps < 50) console.log(`  ! ${name}: only ${filmFps.toFixed(0)} film fps in motion — lower rate (e.g. 0.4) or dpr, or close other apps`)
    await ctx.close()
  }

  return { take, close: () => browser.close(), F, C }
}
