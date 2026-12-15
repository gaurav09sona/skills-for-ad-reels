# DevTools Profiling — Full Walkthrough

## Chrome DevTools Performance Panel

### Setup

1. Open DevTools (`F12` or `Cmd+Option+I`)
2. Go to **Performance** tab
3. In Performance settings (⚙️): enable **CPU throttling** (4× or 6× slowdown) to simulate mid-range mobile
4. Click **⏺ Record** → interact with animation → **Stop**

### Reading the Overview

The top Overview strip shows three lanes:
- **FPS** — green bars; gaps = dropped frames, red bars = very slow frames (< 20fps)
- **CPU** — how busy the CPU was each second
- **NET** — network activity

Zoom in on the FPS lane by clicking-and-dragging. The goal is a consistent green bar at 60fps (or 120fps on ProMotion).

### Flame Chart Reading

The Main thread shows a **flame chart** — nested blocks representing function calls. Time flows left to right; depth shows call hierarchy.

**Find the dropped frame:**
1. Click on a red bar or a long frame in the FPS lane
2. The flame chart will show the full frame's work
3. Find the tallest bar — that's the most expensive operation in that frame

**Identify the type of work:**
- **🟡 JavaScript blocks** ("Evaluate Script", "Function Call") — scripting overhead
- **🟣 Layout / Recalculate Style** — CSS property triggered layout or style recalc
- **🟢 Paint / Composite Layers** — element was repainted

A blocked frame typically shows:
```
[Long purple "Layout"] ← caused by width/height/top/left animation
[Long green "Paint"]   ← caused by large repaint region
[Many interleaved purple + green] ← layout thrashing
```

### Bottom-Up and Call Tree Tabs

Below the flame chart, use:
- **Bottom-Up** — shows most expensive functions by total self time. First entry = biggest culprit.
- **Call Tree** — shows call hierarchy from root. Follow the heaviest branch to find exact function.
- **Event Log** — chronological list of all events. Filter by "Paint" or "Layout" to find all occurrences.

---

## Layers Panel Walkthrough

DevTools → **More Tools** → **Layers** (may need to show while DevTools is open)

1. Scroll or hover in the Layers panel to orbit the 3D layer view
2. Each colored tile = one GPU compositing layer
3. Click a tile to see:
   - **Why composited** — reason the layer exists (e.g., "Has a 3D transform", "Will-change")
   - **Paint count** — how many times this layer has been repainted (high number on animated layers = bad)
   - **Memory** — VRAM this layer consumes

**Healthy layer count:** < 50
**Warning signs:**
- Hundreds of layers with reason "Has transform" — likely `transform: translateZ(0)` applied too broadly
- One enormous layer consuming > 50MB — should be split or reduced

---

## Rendering Panel (Paint Flashing)

DevTools → **More Tools** → **Rendering**  
Enable **Paint Flashing** → green highlights appear on every repaint in real-time.

**What to look for:**
- Large green regions during animation → something is triggering paint that should be composited
- Entire page flashing on scroll → a fixed element or body background is triggering global repaint
- Specific element flashing on hover → its hover CSS includes a paint-triggering property

**Common cause:** `box-shadow` on `:hover` — replace with pseudo-element trick.

---

## Firefox Developer Tools

Firefox Performance tools use the same concepts with different naming:

- **Waterfall** tab = Chrome's Timeline
- **Call Tree** tab = same
- **Frame Rate** graph at top = Chrome's FPS lane
- **Compositor** section shows compositing work

Firefox is particularly useful for detecting paint invalidations — its "Paint" category in the waterfall is more granular than Chrome's.

---

## Mobile Remote Debugging

### Android (Chrome DevTools)

1. Enable **USB Debugging** on Android: Settings → About Phone → tap Build Number 7× → Developer Options → USB Debugging
2. Connect phone via USB cable
3. On desktop Chrome: navigate to `chrome://inspect`
4. Find device in **Remote Target** section → click **Inspect** under the browser tab
5. A DevTools window appears, connected to the real device
6. Use Performance tab as normal — profiling runs on actual device hardware

### iOS (Safari Web Inspector)

1. On iPhone: Settings → Safari → Advanced → Web Inspector (On)
2. Connect to Mac via USB
3. Open Safari on Mac → Develop menu → [Your iPhone] → [tab]
4. Safari Web Inspector opens — use Timeline tab for performance profiling

### What Remote Profiling Reveals That Simulation Doesn't

- **GPU limits** — phone GPU may drop frames that desktop GPU handles easily
- **Thermal throttling** — phone CPU drops to 60% speed after 5 minutes of sustained load
- **Real touch latency** — simulated touch in DevTools doesn't capture hardware input delay
- **Actual `filter: blur()` behavior** — on some Android WebViews it triggers paint, not composition
