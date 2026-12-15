# Frame Pacing & Scroll Capture

Measuring whether a scroll-scrubbed splash actually holds 60fps, and recording the
motion so it can be reviewed without a human scrolling.

Provided by the `chrome-devtools` MCP server (configured in `.mcp.json` at the repo
root). This is a **diagnostic** tool — it does not replace `playwright-cli` for the
Rule 7 verification gate. Use Playwright to prove the page renders; use this to prove
it renders *smoothly*.

## Setup

The server is declared per-project, so it loads automatically for anyone working in
this repo. Two prerequisites:

1. **Node / npx** on PATH. First run downloads the package.
2. **ffmpeg** — required for `screencast_start` / `screencast_stop`. The repo already
   ships an installer:

   ```bash
   python scripts/install_ffmpeg.py          # installs to ~/.cache/parallax-web-design/ffmpeg/bin
   python scripts/install_ffmpeg.py --which  # prints the resolved path
   ```

   That cache directory is **not** on PATH. Export the resolved path once so the MCP
   server can find it:

   ```bash
   # bash / git-bash
   export PARALLAX_FFMPEG="$(python scripts/install_ffmpeg.py --which)"
   ```

   ```powershell
   # PowerShell
   $env:PARALLAX_FFMPEG = (python scripts/install_ffmpeg.py --which)
   ```

   If `ffmpeg` is already on PATH, skip this — the config falls back to `ffmpeg`.

The browser runs `--isolated`, so every session gets a throwaway profile. No logins,
no cookie reuse, no persistent state between runs. That is deliberate: pacing numbers
should not depend on what a previous run left behind.

## Recipe A — frame pacing under a driven scroll

The core measurement. A human scrolling with a trackpad produces inconsistent input,
which makes runs incomparable. Drive the scroll from script instead, at a fixed
duration, so two runs can be diffed.

1. `navigate_page` to the local dev URL.
2. Let the sequence preload — the first frames are always slow and will pollute the
   trace. Scroll to the bottom, back to the top, then wait.
3. `performance_start_trace` with `reload: false`, `autoStop: false`.
4. `evaluate_script` with the driver below.
5. `performance_stop_trace`, then `performance_analyze_insight` on anything flagged.

Two things the driver must get right, both learned the hard way:

- **Scope the pass to the pinned section, not the document.** A splash is usually one
  section of a long page. Scrolling 0 -> 100% of the document spends most of the pass
  below the splash, where the IntersectionObserver has suspended it, and the numbers
  describe nothing.
- **Measure painted pixels, not the controller's own frame index.** Every good
  implementation substitutes the nearest decoded frame when the requested one has not
  downloaded — and then records the *requested* index as rendered. Ask the controller
  and it will report zero staleness while the canvas sits frozen. Hash the canvas
  instead.

```js
async () => {
  const el = document.scrollingElement;
  el.style.scrollBehavior = 'auto';
  const section = document.querySelector('.splash-sequence');   // the pinned section
  const canvas = section.querySelector('canvas');
  const ctx = canvas.getContext('2d', { willReadFrequently: true });

  el.scrollTop = 0;
  await new Promise((r) => setTimeout(r, 400));
  const top = section.getBoundingClientRect().top + el.scrollTop;
  const range = section.getBoundingClientRect().height - window.innerHeight;

  const DURATION = 6000; // 12000 for a realistic human scroll
  const stamps = [];
  const sigs = [];

  // Cheap perceptual signature: one mid scanline, every 16th pixel.
  const sig = () => {
    const d = ctx.getImageData(0, canvas.height >> 1, canvas.width, 1).data;
    let a = 0;
    for (let i = 0; i < d.length; i += 64) a = (a * 31 + d[i]) | 0;
    return a;
  };

  await new Promise((resolve) => {
    const t0 = performance.now();
    const step = (now) => {
      const p = Math.min((now - t0) / DURATION, 1);
      el.scrollTop = top + range * p;
      stamps.push(now);
      sigs.push(sig());
      if (p < 1) requestAnimationFrame(step);
      else resolve();
    };
    requestAnimationFrame(step);
  });

  const deltas = stamps.slice(1).map((t, i) => t - stamps[i]);
  const sorted = [...deltas].sort((a, b) => a - b);
  const at = (q) => sorted[Math.min(sorted.length - 1, Math.floor(sorted.length * q))];
  const mean = deltas.reduce((a, b) => a + b, 0) / deltas.length;

  let changes = 0;
  const holds = [];
  let run = 1;
  for (let i = 1; i < sigs.length; i++) {
    if (sigs[i] !== sigs[i - 1]) { changes++; holds.push(run); run = 1; } else run++;
  }
  holds.push(run);
  holds.sort((a, b) => a - b);

  return {
    rafFrames: deltas.length,
    avgFps: +(1000 / mean).toFixed(1),
    p95: +at(0.95).toFixed(2),
    worst: +sorted[sorted.length - 1].toFixed(2),
    stalls: deltas.filter((d) => d > 50).length,
    // the numbers that decide perceived smoothness:
    distinctImagesPainted: new Set(sigs).size,
    longestHoldMs: +(holds[holds.length - 1] * mean).toFixed(0),
    medianHoldFrames: holds[Math.floor(holds.length / 2)],
  };
}
```

**Read the two sources together.** The driver's rAF deltas tell you *that* frames were
missed and where in the scroll. The trace tells you *why* — image decode, long task,
layout, or GPU. Neither alone is enough. The rAF timing is also a proxy for presented
frames rather than a direct measurement of them; when the two disagree, believe the
trace.

### Thresholds

On an unthrottled dev machine at 1440x900:

| Metric | Pass | Investigate |
|---|---|---|
| `avgFps` | >= 58 | < 55 |
| `p95` frame time | <= 20ms | > 25ms |
| `stalls` (>50ms) | 0 | any |
| `distinctImagesPainted` | >= 95% of frame count | < 80% |
| `longestHoldMs` | <= 100ms | > 250ms |

`distinctImagesPainted` is the one to lead with. A sequence can report 144fps while
painting eleven distinct images — that is a frozen splash with a healthy rAF loop.

A dev machine is the easy case. Recipe C is the one that matters.

## Recipe B — capture the scroll as video

`screencast_start`, then the Recipe A driver, then `screencast_stop`, writing to
`docs/perf/scroll-<label>.webm`. Useful for:

- Reviewing motion without asking the user to scroll it themselves
- Before/after comparison on a pacing fix
- Catching a stale canvas — the scroll advances but the drawn frame does not, which
  shows up as visible stepping that a pure fps number will not reveal

Capture cost is real. Encoding competes with the page for CPU, so a screencast run
will report slightly worse pacing than a clean run. **Never take pacing numbers from a
recorded run** — do one pass for the video, a separate pass for the trace.

## Recipe C — pacing on a slow device

Where scroll-scrubbed splashes actually fall over. `emulate` before running the driver:

- `cpuThrottlingRate: 4` — approximates a mid-tier laptop; `6` for a low-end phone
- `viewport: "390x844x3,mobile,touch"` — mobile crop at DPR 3, which is also the
  worst case for canvas fill cost
- `networkConditions: "Fast 4G"` — exposes whether the batched lazy loader keeps
  ahead of the scroll or starves it

Then repeat Recipe A. Relax the thresholds to `avgFps >= 30`, no stalls over 100ms.
The failure signature to watch for is fps that is fine at the start and collapses
mid-scroll: that is the loader losing the race, not a rendering cost problem.

**A reload is not a cold test.** Chrome caches frame URLs, and the second run through a
sequence measures a warm disk cache no first-time visitor will ever have. Serve the
build on a *fresh port* for each cold run — a different origin partitions the cache,
and it is the only reliable way to see first-visit behaviour.

Run both a fast pass (6s) and a realistic one (12s). They fail differently: a fast
scroll outruns the loader, a slow one gives it time to fall behind and stay behind.

## Recipe D — frame sequence load behaviour

`list_network_requests` filtered to `image` after a full scroll pass answers the
questions the asset budget in SKILL.md cares about:

- Total bytes actually fetched vs. the 30 MiB desktop / 10 MiB mobile budget
- Whether frames arrive in batches (correct) or all at once (lazy loading broken)
- Whether any frame 404s — a gap in the sequence reads as a freeze, not an error
- Whether the poster / first frame is fetched at high priority ahead of the rest

`get_network_request` on a single frame confirms cache headers, which decide whether
a second visit is instant or repeats the whole download.

## Where output goes

Write traces, screencasts and heap snapshots to `docs/perf/`. That directory is
gitignored — these are large, machine-specific artifacts and comparing them across
machines is meaningless.

```
docs/perf/
├── trace-desktop-baseline.json.gz
├── trace-desktop-after-fix.json.gz
├── scroll-desktop.webm
└── pacing.md            # committed: the numbers and what changed
```

Commit the *numbers*, not the artifacts. A short `pacing.md` with the Recipe A table
per run is what makes a regression visible three months later.

## Troubleshooting

**`screencast_start` fails or the tool is missing** — ffmpeg was not resolved. Check
`PARALLAX_FFMPEG` is exported in the shell that launched the agent, and that the value
is an absolute path to the binary. If the args in `.mcp.json` show up literally as
`${PARALLAX_FFMPEG:-ffmpeg}` in an error message, your client did not expand the
variable; hardcode the path from `install_ffmpeg.py --which` into `.mcp.json` locally
(and do not commit that).

**Pacing is worse than the browser feels** — check for an open DevTools window, a
screencast still running, or a second Chrome instance from a previous session. Also
confirm the driver actually ran to completion; a `frames` count far below
`DURATION / 16.7` means something cancelled the rAF loop.

**Numbers vary wildly between runs** — the sequence was not fully warmed. Do the
scroll-to-bottom-and-back preload pass before tracing, every time.

**Everything is 60fps but it looks wrong** — pacing is fine and the problem is frame
selection. Compare scroll progress against the drawn frame index directly rather than
measuring time.
