# Advanced Text Layout Reference

## Table of Contents
1. The Text Measurement Problem
2. Pretext Library — Core Concepts
3. API Reference
4. Integration Patterns
5. Use Case Implementations
6. When to Use What

---

## 1. The Text Measurement Problem

### Why CSS Text Layout Breaks Down

The browser's text rendering pipeline was designed for static documents:
1. Load font → shape glyphs → measure combined width
2. Determine line breaks → position lines vertically
3. Each step requires the rendering engine's internal layout tree
4. Every measurement triggers synchronous layout reflow

**The performance cost:**
- Measuring one text block = recalculating positions of ALL elements on the page
- Measuring 500 text blocks in sequence = 500 full layout passes
- This is called "layout thrashing" — the single largest source of jank on the web
- Chrome DevTools flags it with red bars; Lighthouse docks your performance score

**What CSS cannot do:**
- Know the height of text before rendering it to the DOM
- Size a container to the tightest possible width that preserves line count (shrinkwrap)
- Measure thousands of variable-height items for virtualization without rendering them
- Flow text across multiple columns with dynamic, responsive rebalancing at 120fps

### Traditional Workarounds (and their costs)

| Technique | Problem |
|-----------|---------|
| `getBoundingClientRect()` | Triggers synchronous reflow every call |
| `offsetHeight` / `scrollHeight` | Same — forces layout recalculation |
| Hidden measuring div | Still requires DOM insert + reflow + remove |
| Estimated heights | Causes visible jumps when real content renders |
| `ResizeObserver` | Fires asynchronously, always at least one frame late |
| `IntersectionObserver` | Reports visibility, not dimensions |
| `content-visibility: auto` | Helps with rendering cost but breaks scroll position |

---

## 2. Pretext Library — Core Concepts

**What it is:** A pure TypeScript library that implements text measurement in userland using Canvas `measureText` as the font engine, bypassing the DOM entirely.

**Install:**
```bash
npm install @chenglou/pretext
# or
bun install @chenglou/pretext
```

**Key properties:**
- Few KBs in size
- Zero DOM reads in the hot path (scroll, resize)
- Supports all languages: Latin, CJK, Arabic (RTL), Korean, mixed-direction, emoji
- Renders to DOM, Canvas, or SVG
- ~500x faster than DOM measurement for batch operations
- Aware of browser quirks (emoji width differences between Chrome/Firefox/Safari)

**How it was built:**
The library was developed by showing AI coding tools (Claude Code, Codex) the browser's ground truth rendering, then having them measure and iterate against those measurements at every significant container width, running over weeks. This AI-friendly iteration method produced comprehensive coverage across fonts, languages, and edge cases.

### Architecture

```
Input Text → prepare() → Prepared Object → layout() → { lineCount, height }
                                          → layoutWithLines() → Full line data
                                          → walkLineRanges() → Streaming line iterator
```

- `prepare()` parses text into segments, handles bidi, line breaking rules, and glyph measurement
- `layout()` is the fast path — returns just dimensions
- `layoutWithLines()` returns full line-by-line data for rendering
- `walkLineRanges()` streams lines one at a time — ideal for virtualization

---

## 3. API Reference

### prepare(text, font, options?)

Prepares text for measurement. This is the expensive step — do it once, reuse across multiple `layout()` calls.

```typescript
import { prepare } from '@chenglou/pretext'

const prepared = prepare(
  'Your text content here. Supports all languages: 你好世界 مرحبا',
  '16px Inter',  // CSS font shorthand
  {
    whiteSpace: 'normal', // or 'pre-wrap' to preserve whitespace
  }
)
```

**Important:** Use named fonts, not `system-ui`. The system-ui font resolves to different optical variants than DOM on macOS, causing measurement inaccuracy.

### layout(prepared, maxWidth, lineHeight)

Fast path — returns just dimensions. Use this in resize handlers and virtualization.

```typescript
import { prepare, layout } from '@chenglou/pretext'

const prepared = prepare('Hello world, this is a test', '16px Inter')
const result = layout(prepared, 300, 24)
// result = { lineCount: 2, height: 48 }
```

### layoutWithLines(prepared, maxWidth, lineHeight)

Returns full line data including text content and character positions.

```typescript
import { prepare, layoutWithLines } from '@chenglou/pretext'

const prepared = prepare('Hello world, this is a longer text', '16px Inter')
const result = layoutWithLines(prepared, 200, 24)

result.lines.forEach(line => {
  console.log(line.text)   // 'Hello world, this'
  console.log(line.width)  // 142.5
  console.log(line.start)  // LayoutCursor { segmentIndex, graphemeIndex }
  console.log(line.end)    // LayoutCursor
})
```

### walkLineRanges(prepared, maxWidth)

Streaming line iterator — yields lines one at a time without allocating the full array. Ideal for virtualization where you only need visible lines.

```typescript
import { prepare, walkLineRanges } from '@chenglou/pretext'

const prepared = prepare(longText, '16px Inter')

// Walk lines until you have enough to fill the viewport
let totalHeight = 0
const visibleLines = []
for (const range of walkLineRanges(prepared, containerWidth)) {
  visibleLines.push(range)
  totalHeight += lineHeight
  if (totalHeight > viewportHeight + buffer) break
}
```

### prepareWithSegments(text, font, options?)

Rich text variant — preserves segment boundaries for styled text rendering.

```typescript
import { prepareWithSegments } from '@chenglou/pretext'

const prepared = prepareWithSegments(
  'Hello world with segments',
  '16px Inter'
)
// Access segment-level data for custom rendering (bidi levels, etc.)
```

### clearCache()

Clears Pretext's internal measurement caches. Call when switching fonts dynamically.

```typescript
import { clearCache } from '@chenglou/pretext'
clearCache()
```

---

## 4. Integration Patterns

### Vanilla JavaScript — Virtualized List

```javascript
import { prepare, layout } from '@chenglou/pretext'

class VirtualizedTextList {
  constructor(container, items, font, lineHeight) {
    this.container = container
    this.items = items
    this.font = font
    this.lineHeight = lineHeight
    this.containerWidth = container.clientWidth

    // Pre-measure all items (fast — no DOM)
    this.prepared = items.map(text => prepare(text, font))
    this.heights = this.prepared.map(p =>
      layout(p, this.containerWidth, lineHeight).height + 32 // + padding
    )

    // Build cumulative offset index
    this.offsets = [0]
    for (let i = 0; i < this.heights.length; i++) {
      this.offsets.push(this.offsets[i] + this.heights[i])
    }

    this.totalHeight = this.offsets[this.offsets.length - 1]
    this.render()
    this.setupScrollHandler()
    this.setupResizeHandler()
  }

  getVisibleRange(scrollTop, viewportHeight) {
    // Binary search for first visible item
    let start = this.binarySearch(scrollTop)
    let end = this.binarySearch(scrollTop + viewportHeight)
    return { start: Math.max(0, start - 2), end: Math.min(this.items.length, end + 2) }
  }

  binarySearch(offset) {
    let low = 0, high = this.offsets.length - 1
    while (low < high) {
      const mid = (low + high) >>> 1
      if (this.offsets[mid] < offset) low = mid + 1
      else high = mid
    }
    return low
  }

  render() {
    const scrollTop = this.container.scrollTop
    const { start, end } = this.getVisibleRange(scrollTop, this.container.clientHeight)

    // Only render visible items
    const fragment = document.createDocumentFragment()
    for (let i = start; i < end; i++) {
      const el = document.createElement('div')
      el.textContent = this.items[i]
      el.style.cssText = `
        position: absolute;
        top: ${this.offsets[i]}px;
        height: ${this.heights[i]}px;
        width: 100%;
        padding: 16px;
        box-sizing: border-box;
      `
      fragment.appendChild(el)
    }

    this.content.innerHTML = ''
    this.content.appendChild(fragment)
  }

  setupResizeHandler() {
    const ro = new ResizeObserver(() => {
      const newWidth = this.container.clientWidth
      if (newWidth !== this.containerWidth) {
        this.containerWidth = newWidth
        // Re-measure all heights (fast — no DOM reflow)
        this.heights = this.prepared.map(p =>
          layout(p, newWidth, this.lineHeight).height + 32
        )
        this.rebuildOffsets()
        this.render()
      }
    })
    ro.observe(this.container)
  }
}
```

### React — Chat Bubble with Shrinkwrap

```jsx
import { useMemo } from 'react'
import { prepare, layout, walkLineRanges } from '@chenglou/pretext'

function ChatBubble({ text, maxWidth = 400, font = '15px -apple-system, sans-serif' }) {
  const { width, height } = useMemo(() => {
    const prepared = prepare(text, font)
    const fullLayout = layout(prepared, maxWidth, 20)

    // Binary search for tightest width with same line count
    let lo = 0, hi = maxWidth
    while (hi - lo > 1) {
      const mid = (lo + hi) / 2
      if (layout(prepared, mid, 20).lineCount === fullLayout.lineCount) {
        hi = mid
      } else {
        lo = mid
      }
    }

    return {
      width: Math.ceil(hi),
      height: fullLayout.height
    }
  }, [text, maxWidth, font])

  return (
    <div
      style={{
        width: width + 24, // + horizontal padding
        minHeight: height + 16, // + vertical padding
        padding: '8px 12px',
        borderRadius: 16,
        background: '#0b93f6',
        color: 'white',
        fontSize: 15,
        lineHeight: '20px',
      }}
    >
      {text}
    </div>
  )
}
```

### React — Masonry Grid with Pretext Heights

```jsx
import { useMemo, useState, useEffect, useRef } from 'react'
import { prepare, layout } from '@chenglou/pretext'

function MasonryGrid({ items, columns = 3, gap = 16, font = '16px Inter' }) {
  const containerRef = useRef(null)
  const [containerWidth, setContainerWidth] = useState(900)

  useEffect(() => {
    const ro = new ResizeObserver(([entry]) => {
      setContainerWidth(entry.contentRect.width)
    })
    if (containerRef.current) ro.observe(containerRef.current)
    return () => ro.disconnect()
  }, [])

  const positions = useMemo(() => {
    const colWidth = (containerWidth - gap * (columns - 1)) / columns
    const colHeights = new Array(columns).fill(0)
    const padding = 32 // card padding

    return items.map(item => {
      // Measure text height without DOM
      const prepared = prepare(item.text, font)
      const textHeight = layout(prepared, colWidth - padding, 24).height

      // Total card height = image + text + padding
      const cardHeight = (item.imageHeight || 0) + textHeight + padding

      // Place in shortest column
      const col = colHeights.indexOf(Math.min(...colHeights))
      const x = col * (colWidth + gap)
      const y = colHeights[col]

      colHeights[col] += cardHeight + gap

      return { x, y, width: colWidth, height: cardHeight }
    })
  }, [items, columns, gap, containerWidth, font])

  return (
    <div ref={containerRef} style={{ position: 'relative', height: Math.max(...positions.map(p => p.y + p.height)) }}>
      {items.map((item, i) => (
        <div
          key={item.id}
          style={{
            position: 'absolute',
            left: positions[i].x,
            top: positions[i].y,
            width: positions[i].width,
            height: positions[i].height,
          }}
        >
          {/* Card content */}
        </div>
      ))}
    </div>
  )
}
```

### Accordion with Exact Height Animation

```javascript
import { prepare, layout } from '@chenglou/pretext'

function setupAccordion(container, font = '16px Inter', lineHeight = 24) {
  const sections = container.querySelectorAll('.accordion-section')
  const padding = 32

  sections.forEach(section => {
    const trigger = section.querySelector('.accordion-trigger')
    const content = section.querySelector('.accordion-content')
    const text = content.textContent

    // Pre-measure collapsed height (0) and expanded height
    const prepared = prepare(text, font)

    trigger.addEventListener('click', () => {
      const contentWidth = content.clientWidth - padding
      const { height } = layout(prepared, contentWidth, lineHeight)
      const expandedHeight = height + padding

      if (section.classList.contains('open')) {
        content.style.maxHeight = '0px'
        section.classList.remove('open')
      } else {
        content.style.maxHeight = expandedHeight + 'px'
        section.classList.add('open')
      }
    })
  })
}
```

```css
.accordion-content {
  max-height: 0;
  overflow: hidden;
  transition: max-height 300ms cubic-bezier(0.16, 1, 0.3, 1);
}
```

---

## 5. Use Case Implementations

### Dynamic Magazine Layout

Multi-column text that reflows responsively, balanced across columns:

```javascript
import { prepare, walkLineRanges } from '@chenglou/pretext'

function balanceColumns(text, totalWidth, columnCount, gap, font, lineHeight) {
  const colWidth = (totalWidth - gap * (columnCount - 1)) / columnCount
  const prepared = prepare(text, font)

  // Count total lines
  let totalLines = 0
  for (const _range of walkLineRanges(prepared, colWidth)) {
    totalLines++
  }

  // Target lines per column
  const targetPerColumn = Math.ceil(totalLines / columnCount)

  // Walk lines and distribute to columns
  const columns = Array.from({ length: columnCount }, () => [])
  let currentCol = 0
  let linesInCol = 0

  for (const range of walkLineRanges(prepared, colWidth)) {
    columns[currentCol].push(range)
    linesInCol++
    if (linesInCol >= targetPerColumn && currentCol < columnCount - 1) {
      currentCol++
      linesInCol = 0
    }
  }

  return columns.map(col => ({
    lines: col,
    height: col.length * lineHeight
  }))
}
```

### Text Height Cache for Large Lists

```javascript
import { prepare, layout } from '@chenglou/pretext'

class TextHeightCache {
  constructor(font, lineHeight) {
    this.font = font
    this.lineHeight = lineHeight
    this.cache = new Map() // key: `${text}:${width}` → height
    this.prepared = new Map() // key: text → prepared
  }

  getHeight(text, width) {
    const key = `${text}:${width}`
    if (this.cache.has(key)) return this.cache.get(key)

    let prepared = this.prepared.get(text)
    if (!prepared) {
      prepared = prepare(text, this.font)
      this.prepared.set(text, prepared)
    }

    const { height } = layout(prepared, width, this.lineHeight)
    this.cache.set(key, height)
    return height
  }

  invalidateWidth() {
    // When container resizes, clear height cache but keep prepared text
    this.cache.clear()
  }

  invalidateAll() {
    this.cache.clear()
    this.prepared.clear()
  }
}
```

---

## 6. When to Use What

| Scenario | Solution |
|----------|----------|
| Static blog post, article | Standard CSS — no measurement needed |
| Simple card grid with fixed content | CSS Grid — heights don't depend on text |
| Chat interface with variable-length messages | **Pretext** — shrinkwrap + virtualization |
| Infinite scroll feed with text content | **Pretext** — pre-measure heights for virtualization |
| Masonry layout with text-heavy cards | **Pretext** — calculate card heights without DOM |
| Accordion with smooth height animation | **Pretext** — know exact expanded height before animating |
| Magazine-style multi-column layout | **Pretext** — balance text across columns dynamically |
| Dashboard with resizable panels containing text | **Pretext** — recalculate heights on resize without reflow |
| Static marketing landing page | Standard CSS — content is fixed and known |
| Form with dynamic validation messages | CSS — messages are short, reflow cost is trivial |

**Rule of thumb:** If you need to know text height BEFORE rendering, or if you measure text height in a loop (resize, scroll, virtualization), use Pretext. For everything else, CSS is fine.
