// Finds playwright(-core) and a Chrome to drive, wherever they are installed.
//   PLAYWRIGHT_PATH=/path/to/playwright-core/index.mjs   (optional override)
//   CHROME_PATH=/path/to/chrome                          (optional override)
import { createRequire } from 'module'
import { execSync } from 'child_process'
import fs from 'fs'
import path from 'path'
import { pathToFileURL } from 'url'

const NAMES = ['playwright-core', 'playwright']

function entryOf(dir) {
  return ['index.mjs', 'index.js'].map((f) => path.join(dir, f)).find((f) => fs.existsSync(f))
}

async function load() {
  if (process.env.PLAYWRIGHT_PATH) return import(pathToFileURL(process.env.PLAYWRIGHT_PATH).href)
  const dirs = []
  // 1. Installed next to the demo source or in the project
  for (const base of [process.cwd(), path.dirname(new URL(import.meta.url).pathname)]) {
    const req = createRequire(path.join(base, 'noop.js'))
    for (const n of NAMES) {
      try { dirs.push(path.dirname(req.resolve(`${n}/package.json`))) } catch {}
    }
  }
  // 2. Global installs, including copies nested inside other global CLIs
  let root = ''
  try { root = execSync('npm root -g', { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim() } catch {}
  if (root && fs.existsSync(root)) {
    for (const n of NAMES) dirs.push(path.join(root, n))
    for (const d of fs.readdirSync(root)) for (const n of NAMES) dirs.push(path.join(root, d, 'node_modules', n))
  }
  for (const d of dirs) {
    const e = entryOf(d)
    if (e) {
      const m = await import(pathToFileURL(e).href)
      return m.chromium ? m : m.default
    }
  }
  throw new Error('playwright-core not found. Run `npm i -D playwright-core` in the demo folder, or set PLAYWRIGHT_PATH to its index.mjs.')
}

export async function launch(opts = {}) {
  const pw = await load()
  const exe = process.env.CHROME_PATH || [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
  ].find((p) => fs.existsSync(p))
  return pw.chromium.launch({ ...(exe ? { executablePath: exe } : {}), ...opts })
}
