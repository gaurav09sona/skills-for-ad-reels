# Component catalog

All 33 primitives in the registry. Every one depends on `motion`; the "extra" column lists
anything beyond that.

Install any of them:

```bash
NODE_OPTIONS=--dns-result-order=ipv4first npx motion-primitives@latest add <name>
# or
NODE_OPTIONS=--dns-result-order=ipv4first npx shadcn@latest add "https://motion-primitives.com/c/<name>.json"
```

Docs page: `https://motion-primitives.com/docs/<name>` (403s automated fetchers — read the source
at `raw.githubusercontent.com/ibelick/motion-primitives/main/components/core/<name>.tsx` instead).

## Text

| Name | Extra | What it does |
|---|---|---|
| `text-effect` | — | Staggered reveal per word/char/line, 5 presets |
| `text-loop` | — | Cycles through phrases on an interval |
| `text-morph` | — | Letters travel between two strings (shared layout) |
| `text-roll` | — | Per-letter 3D flip-in |
| `text-scramble` | — | Decode/hacker scramble |
| `text-shimmer` | — | Sliding gradient sheen across text |
| `text-shimmer-wave` | — | Per-letter 3D wave + sheen |
| `spinning-text` | — | Text laid out on a rotating circle |

Full API for all of these → `text-primitives.md`.

## Numbers

| Name | Extra | What it does |
|---|---|---|
| `animated-number` | — | Spring-interpolated counter |
| `sliding-number` | `react-use-measure` | Odometer, per-digit rolling reels |

## Reveal & layout

| Name | Extra | What it does |
|---|---|---|
| `in-view` | — | Runs variants when the element enters the viewport |
| `animated-group` | — | Staggers arbitrary children; 10 presets |
| `transition-panel` | — | Animated swap between panel states (tabs, steps) |
| `scroll-progress` | — | Scroll-linked progress indicator |
| `progressive-blur` | — | Gradient blur mask over an edge |

## Overlays

| Name | Extra | What it does |
|---|---|---|
| `dialog` | — | Modal with enter/exit animation |
| `morphing-dialog` | — | Dialog that grows out of its trigger element |
| `morphing-popover` | — | Popover that morphs from its trigger |
| `accordion` | — | Animated collapsible sections |
| `disclosure` | — | Single show/hide with height animation |

## Pointer-reactive

| Name | Extra | What it does |
|---|---|---|
| `cursor` | — | Custom animated cursor |
| `magnetic` | — | Element pulls toward the pointer |
| `spotlight` | — | Radial light that follows the pointer |
| `tilt` | — | 3D tilt on pointer position |
| `glow-effect` | — | Animated glow behind an element |
| `border-trail` | — | Light traveling around a border |

## Media & navigation

| Name | Extra | What it does |
|---|---|---|
| `carousel` | `lucide-react` | Animated carousel with indicators |
| `infinite-slider` | `react-use-measure` | Seamless marquee, horizontal or vertical |
| `image-comparison` | — | Before/after slider |
| `dock` | `lucide-react` | macOS-style magnifying dock |
| `toolbar-dynamic` | `lucide-react` | Dynamic-island style toolbar |
| `toolbar-expandable` | `lucide-react`, `react-use-measure` | Toolbar that expands into panels |
| `animated-background` | — | Shared highlight that slides between tabs/cards |

## Picking between the close ones

- **`animated-background` vs `transition-panel`** — the former animates the *indicator* behind a
  set of tabs; the latter animates the *content* that swaps.
- **`dialog` vs `morphing-dialog`** — morphing needs a trigger element to grow from and shared
  layout ids; plain `dialog` is the safe default for forms.
- **`in-view` vs `animated-group`** — `in-view` is the trigger, `animated-group` is the stagger.
  Nest them for "stagger a grid when it scrolls into view".
- **`infinite-slider` vs `carousel`** — infinite-slider is decorative and never stops (logo walls);
  carousel is user-driven with discrete slides.
- **`glow-effect` vs `spotlight` vs `border-trail`** — glow sits behind the element, spotlight
  tracks the pointer inside it, border-trail runs along the edge.
