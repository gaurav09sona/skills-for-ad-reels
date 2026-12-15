// Learn the product from the running app instead of reading its source: brand values (CSS variables,
// computed colours, fonts, radii, gradients), logo and font candidates, copy, and a map of clickable
// controls with selectors for capture.mjs. Prints a compact summary; full detail goes to scan.json,
// and a small screenshot per page to scan/<page>.jpg.
//   node scan.mjs <appUrl> [/route ...] [--src <projectDir>]
// --src also lists the few source files worth spot-reading (theme/tokens, logo, fonts, illustrations).
import fs from 'fs'
import path from 'path'
import { fileURLToPath } from 'url'
import { launch } from './pw.mjs'

const ROOT = path.dirname(fileURLToPath(import.meta.url))
const args = process.argv.slice(2)
const si = args.indexOf('--src')
const SRC = si >= 0 ? path.resolve(args.splice(si, 2)[1]) : null
const [url = process.env.APP_URL || 'http://localhost:5173/', ...routes] = args
const pages = ['', ...routes].map((r) => new URL(r || '', url).href)
const shots = path.join(ROOT, 'scan')
fs.mkdirSync(shots, { recursive: true })

const b = await launch()
const ctx = await b.newContext({ viewport: { width: 1440, height: 810 }, deviceScaleFactor: 2 / 3 })
const p = await ctx.newPage()
const result = { url, pages: [] }

for (const [i, href] of pages.entries()) {
  const errs = []
  p.on('pageerror', (e) => errs.push(String(e).slice(0, 160)))
  await p.goto(href, { waitUntil: 'networkidle' }).catch(() => p.goto(href))
  await p.waitForTimeout(1500)
  const data = await p.evaluate((withBrand) => {
    const hex = (c) => {
      const m = c && c.match(/rgba?\(([\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)(?:[ ,/]+([\d.]+))?/)
      if (!m || (m[4] !== undefined && +m[4] < 0.5)) return null
      return '#' + [m[1], m[2], m[3]].map((v) => (+v | 0).toString(16).padStart(2, '0')).join('')
    }
    const sat = (h) => { const [r, g, b] = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255); const mx = Math.max(r, g, b), mn = Math.min(r, g, b); return mx < 0.35 ? 0 : (mx - mn) / mx }
    const vis = (el) => { const r = el.getBoundingClientRect(), s = getComputedStyle(el); return r.width > 2 && r.height > 2 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05 }
    const tally = (m, k, w) => k && m.set(k, (m.get(k) || 0) + w)
    const top = (m, n) => [...m.entries()].sort((a, b) => b[1] - a[1]).slice(0, n).map(([k]) => k)
    const all = [...document.querySelectorAll('body *')].filter(vis).slice(0, 4000)
    const out = { title: document.title, copy: [...document.querySelectorAll('h1,h2,h3,[class*="title" i]')].filter(vis).map((e) => (e.innerText || '').trim().replace(/\s+/g, ' ')).filter((x) => x && x.length < 90).slice(0, 8) }

    if (withBrand) {
      // Design-intent tokens: custom properties on :root / html / body / theme selectors.
      const vars = {}
      for (const sh of document.styleSheets) {
        let rules; try { rules = sh.cssRules } catch { continue }
        const walk = (rs) => { for (const r of rs) { if (r.cssRules && !r.style) walk(r.cssRules); else if (r.style && /^(:root|html|body|\[data-theme|\.dark|\.light|:host)/.test(r.selectorText || '')) for (const k of r.style) if (k.startsWith('--')) vars[k] = r.style.getPropertyValue(k).trim() } }
        walk(rules)
      }
      const pick = (re) => Object.entries(vars).filter(([k, v]) => re.test(k) || re.test(v)).slice(0, 30)
      out.vars = {
        color: pick(/^#|rgb|hsl|oklch|color|accent|brand|primary|bg|fg|ink|paper|surface/i).filter(([, v]) => /^#|rgb|hsl|oklch|lab\(/.test(v)),
        font: pick(/font|family/i).filter(([k]) => /font|family/i.test(k)),
        radius: pick(/radius|rounded/i).filter(([k]) => /radius|rounded/i.test(k)),
        shadow: pick(/shadow/i).filter(([k]) => /shadow/i.test(k)),
        gradient: Object.entries(vars).filter(([, v]) => /gradient/.test(v)).slice(0, 6),
      }
      const bs = getComputedStyle(document.body), hs = getComputedStyle(document.querySelector('h1,h2,h3') || document.body)
      const area = new Map(), text = new Map(), accent = new Map(), radii = new Map(), grads = new Set()
      for (const el of all) {
        const s = getComputedStyle(el), r = el.getBoundingClientRect(), a = r.width * r.height
        tally(area, hex(s.backgroundColor), a)
        if (el.childNodes.length && [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) tally(text, hex(s.color), (el.innerText || el.textContent || '').length)
        const h = hex(s.backgroundColor)
        if (h && sat(h) > 0.35 && a < 1440 * 810 * 0.25) tally(accent, h, el.matches('button,a,[role=button],input[type=submit]') ? a * 4 : a)
        if (parseFloat(s.borderTopLeftRadius) > 0 && a > 40000) tally(radii, s.borderTopLeftRadius, a)
        if (/gradient/.test(s.backgroundImage)) grads.add(s.backgroundImage.slice(0, 300))
      }
      const fam = (f) => f.split(',')[0].replace(/["']/g, '').trim()
      out.computed = {
        paper: hex(bs.backgroundColor) || top(area, 1)[0], ink: hex(bs.color), text: top(text, 4), surfaces: top(area, 4),
        accents: top(accent, 4), radius: top(radii, 3), gradients: [...grads].slice(0, 4),
        bodyFont: fam(bs.fontFamily), bodyWeight: bs.fontWeight, headFont: fam(hs.fontFamily), headWeight: hs.fontWeight, headTracking: hs.letterSpacing, headSize: hs.fontSize,
      }
      out.fontFaces = [...document.fonts].filter((f) => f.status === 'loaded').map((f) => `${f.family.replace(/["']/g, '')} ${f.weight}`).filter((v, i, a) => a.indexOf(v) === i).slice(0, 10)
      const urls = []
      for (const sh of document.styleSheets) { let rs; try { rs = sh.cssRules } catch { continue } for (const r of rs) if (r.constructor.name === 'CSSFontFaceRule') { const m = r.style.getPropertyValue('src').match(/url\(["']?([^"')]+\.(woff2|woff|ttf|otf)[^"')]*)/); if (m) urls.push({ family: r.style.getPropertyValue('font-family').replace(/["']/g, ''), weight: r.style.getPropertyValue('font-weight') || '400', url: new URL(m[1], sh.href || location.href).href }) } }
      out.fontFiles = urls.slice(0, 8)
      const logos = []
      for (const el of document.querySelectorAll('header img, nav img, [class*="logo" i] img, img[alt*="logo" i], img[class*="logo" i], img[src*="logo" i], header svg, nav svg, [class*="logo" i] svg, a[href="/"] svg, a[href="/"] img')) {
        if (!vis(el)) continue
        const r = el.getBoundingClientRect()
        if (r.width < 16) continue
        logos.push(el.tagName === 'IMG' ? { src: el.currentSrc || el.src, w: r.width | 0, h: r.height | 0 } : { svg: el.outerHTML.slice(0, 20000), w: r.width | 0, h: r.height | 0 })
        if (logos.length >= 3) break
      }
      const icon = document.querySelector('link[rel*="icon"][href$=".svg"], link[rel="apple-touch-icon"]')
      if (icon) logos.push({ src: icon.href, icon: true })
      out.logos = logos
      out.images = [...document.images].filter((im) => vis(im) && im.naturalWidth > 120 && !/logo|avatar|photo|\.jpe?g/i.test(im.src)).map((im) => im.currentSrc || im.src).filter((v, i, a) => a.indexOf(v) === i).slice(0, 8)
    }

    // Clickable controls, with a selector capture.mjs can use and where they sit.
    const q = (s) => JSON.stringify(s)
    const sel = (el) => {
      const tag = el.tagName.toLowerCase(), label = el.getAttribute('aria-label'), txt = (el.innerText || el.value || '').trim().replace(/\s+/g, ' ')
      if (el.dataset.testid) return `[data-testid=${q(el.dataset.testid)}]`
      if (el.id && !/\d{3,}|:|^radix|^headlessui/.test(el.id)) return `#${CSS.escape(el.id)}`
      if (label) return `${tag}[aria-label=${q(label)}]`
      if (txt && txt.length < 40) return `${tag}:has-text(${q(txt)})`
      if (el.placeholder) return `${tag}[placeholder=${q(el.placeholder)}]`
      if (tag === 'a' && el.getAttribute('href')) return `a[href=${q(el.getAttribute('href'))}]`
      return null
    }
    const seen = new Set()
    out.controls = [...document.querySelectorAll('button,a[href],input,textarea,select,summary,[role=button],[role=tab],[role=menuitem],[role=switch],[role=checkbox],[tabindex="0"]')]
      .filter(vis).map((el) => {
        const r = el.getBoundingClientRect(), s = sel(el)
        if (!s || seen.has(s)) return null
        seen.add(s)
        return [s, Math.round(r.x + scrollX), Math.round(r.y + scrollY), Math.round(r.width), Math.round(r.height)]
      }).filter(Boolean).sort((a, b) => a[2] - b[2] || a[1] - b[1]).slice(0, 60)
    out.scrollHeight = document.documentElement.scrollHeight
    out.links = [...new Set([...document.querySelectorAll('a[href^="/"], a[href^="' + location.origin + '"]')].map((a) => new URL(a.href).pathname))].filter((x) => x !== location.pathname).slice(0, 15)
    return out
  }, i === 0)
  const name = (new URL(href).pathname.replace(/\W+/g, '-').replace(/^-|-$/g, '') || 'home')
  await p.screenshot({ path: path.join(shots, `${name}.jpg`), type: 'jpeg', quality: 70 })
  result.pages.push({ href, name, errors: errs, ...data })
  p.removeAllListeners('pageerror')
}
await b.close()

// Source pointers: the few files worth a spot-read to confirm intent (instead of exploring).
if (SRC) {
  const SKIP = /^(node_modules|\.git|dist|build|\.next|out|coverage|\.turbo|\.cache|DEMO|vendor|\.svelte-kit)$/
  const found = { theme: [], logo: [], font: [], art: [] }
  const walk = (dir, depth) => {
    if (depth > 6) return
    let ents; try { ents = fs.readdirSync(dir, { withFileTypes: true }) } catch { return }
    for (const e of ents) {
      const f = path.join(dir, e.name)
      if (e.isDirectory()) { if (!SKIP.test(e.name)) walk(f, depth + 1); continue }
      const rel = path.relative(SRC, f)
      if (/(tailwind\.config|theme|tokens|variables|globals?|design-system|colou?rs?)\.(c?[jt]s|mjs|css|scss|json)$/i.test(e.name)) found.theme.push([rel, 50])
      else if (/\.(css|scss)$/.test(e.name)) { const s = fs.readFileSync(f, 'utf8').slice(0, 30000); const n = (s.match(/--[\w-]+\s*:/g) || []).length; if (/:root/.test(s) && n > 5) found.theme.push([rel, n]) }
      if (/\.(svg|png|webp)$/i.test(e.name) && /logo|wordmark|brandmark/i.test(e.name)) found.logo.push([rel, 1])
      if (/\.(woff2|woff|ttf|otf)$/i.test(e.name)) found.font.push([rel, 1])
      if (/\.(svg|png|webp)$/i.test(e.name) && /illustrat|mascot|character|sticker|hero|empty/i.test(rel)) found.art.push([rel, 1])
    }
  }
  walk(SRC, 0)
  result.source = Object.fromEntries(Object.entries(found).map(([k, v]) => [k, v.sort((a, b) => b[1] - a[1]).slice(0, k === 'art' ? 8 : 5).map((x) => x[0])]))
  result.sourceRoot = SRC
}
fs.writeFileSync(path.join(ROOT, 'scan.json'), JSON.stringify(result, null, 1))

// Compact summary for the agent.
const h = result.pages[0], c = h.computed || {}
const kv = (arr) => arr.map(([k, v]) => `${k}: ${v}`).join(' · ')
const L = []
L.push(`SCAN ${url}  (full: scan.json · screenshots: scan/*.jpg)`)
L.push(`title: ${h.title} | copy: ${h.copy.join(' / ')}`)
if (h.vars) {
  if (h.vars.color.length) L.push(`vars colour: ${kv(h.vars.color.slice(0, 16))}`)
  if (h.vars.gradient.length) L.push(`vars gradient: ${kv(h.vars.gradient.slice(0, 3))}`)
  if (h.vars.font.length) L.push(`vars font: ${kv(h.vars.font.slice(0, 4))}`)
  if (h.vars.radius.length) L.push(`vars radius: ${kv(h.vars.radius.slice(0, 5))}`)
}
L.push(`computed: paper ${c.paper} · ink ${c.ink} · text ${c.text?.join(' ')} · surfaces ${c.surfaces?.join(' ')} · accents ${c.accents?.join(' ') || '-'} · radius ${c.radius?.join(' ') || '-'}`)
L.push(`type: head ${c.headFont} ${c.headWeight} (${c.headTracking}) · body ${c.bodyFont} ${c.bodyWeight} · loaded ${h.fontFaces?.join(', ')}`)
if (c.gradients?.length) L.push(`gradients in use: ${c.gradients.map((g) => g.slice(0, 120)).join(' | ')}`)
L.push(`logo: ${h.logos?.map((l) => l.src || `inline svg ${l.w}x${l.h}`).join(' · ') || 'none found'} | font files: ${h.fontFiles?.map((f) => f.url.split('/').pop()).join(', ') || '-'}`)
if (h.images?.length) L.push(`illustration candidates: ${h.images.join(' · ')}`)
for (const pg of result.pages) {
  L.push(`\n[${pg.name}] ${pg.href}  height ${pg.scrollHeight}px${pg.errors.length ? '  ERRORS ' + pg.errors.join(' | ') : ''}`)
  L.push(pg.controls.map(([s, x, y, w, hh]) => `${s} @${x},${y} ${w}x${hh}`).join('\n'))
  if (pg === h && pg.links.length) L.push(`routes: ${pg.links.join(' ')}`)
}
if (result.source) L.push(`\nsource (spot-read 1–2, don't explore): theme ${result.source.theme.join(', ') || '-'} | logo ${result.source.logo.join(', ') || '-'} | fonts ${result.source.font.join(', ') || '-'} | art ${result.source.art.join(', ') || '-'}`)
console.log(L.join('\n'))
