// @template — placeholder; init.mjs replaces it from storyboard.json + scan.json.
// The takes for this demo. One take per scene; each records the app doing one thing well.
//   node capture.mjs frames            (all takes)
//   node capture.mjs frames <take>     (re-record one)
// Needs the app running (APP_URL). Durations in the take scripts are FILM ms.
import { createRecorder } from './capture-lib.mjs'

const rec = await createRecorder({
  url: process.env.APP_URL || 'http://localhost:5173/',
  out: process.argv[2] || 'frames',
  only: process.argv[3],
  vw: 1440, vh: 810,
  rate: 0.5,
  scroller: null, // e.g. '.pane' when the app scrolls inside a panel
  // Make the product fill the viewport: hide marketing chrome, scrollbars, text selection.
  hideCss: `
    ::-webkit-scrollbar { display: none }
    body *:not(input):not(textarea) { user-select: none !important; -webkit-user-select: none !important }
  `,
})
const { F, C } = rec

// Put the app into a realistic, data-rich state. Clear storage first: many apps auto-seed
// sample data on an empty store, and seeding on top of that duplicates it.
async function seed(p) {
  await p.goto(C.url)
  await p.evaluate(() => localStorage.clear())
  await p.goto(C.url)
  // await p.evaluate(() => { /* write real-looking records the way the app stores them */ })
}

// 1. Page load — the entrance plays inside the take.
await rec.take(
  'load',
  async (p) => { await seed(p); await p.goto('about:blank') },
  async (a) => {
    a.mark('load')
    await a.p.goto(C.url)
    await a.wait(3400)
  },
)

// 2. A feature — arrive after the entrance has settled, then do one thing.
await rec.take(
  'feature',
  async (p, { settle }) => { await seed(p); await p.goto(C.url); await settle(2400) },
  async (a) => {
    await a.to('button', 600, 0.3, 0.5) // replace with a real selector
    await a.wait(250)
    a.mark('press')
    await a.click()
    await a.wait(4000) // let the result play out; the scene trims what it doesn't need
  },
)

await rec.close()
