---
name: motion-primitives
description: "Install and use motion-primitives (motion-primitives.com) — copy-paste React/Tailwind animation components built on Motion. Covers the text effects (TextEffect reveal, TextLoop cycling, TextMorph, TextRoll, TextScramble, TextShimmer, TextShimmerWave, SpinningText, SlidingNumber, AnimatedNumber) plus the full component catalog (dock, spotlight, tilt, glow, morphing dialog/popover, carousel, cursor, in-view, border trail...). Use when asked for animated text, a text reveal/cycle/scramble/shimmer/morph/roll effect, a hero headline animation, an animated counter, or any motion-primitives component — and when setting the library up in a project."
---

# Motion Primitives

Copy-paste animation components for React + Tailwind, animated with [Motion](https://motion.dev)
(the library formerly published as `framer-motion`). Nothing is imported from an npm package —
each component's source is copied into the project and owned there.

Everything in this skill is mirrored from `ibelick/motion-primitives` @ main, so the vendored
sources in `assets/` are authoritative and work with no network access.

## Route the request

| Ask | Do |
|---|---|
| "set up / install motion primitives" | `references/install.md` |
| A named text effect (scramble, shimmer, morph, roll, loop, reveal…) | `references/text-primitives.md` — full props + copy-paste usage |
| "which component does X?" | `references/catalog.md` — all 33 primitives, deps, one-liners |
| Adding a component, any component | Install step below, then read that component's source in `assets/components/` if vendored, else pull from the registry |

## Prerequisites (verify before writing any component code)

Run these checks first — most motion-primitives breakage is a missing prerequisite, not a bad component.

1. **Tailwind CSS** configured (v3 or v4 both fine).
2. **`motion` installed** — `npm i motion`. Components import from `motion/react`.
   If the project already has `framer-motion` and not `motion`, do **not** install both;
   rewrite the import to `framer-motion` instead (same API for everything here).
3. **`cn` helper** at `lib/utils.ts` — every component imports `@/lib/utils`.
   Source is in `assets/lib/utils.ts`; needs `npm i clsx tailwind-merge`.
4. **`@/*` path alias** in `tsconfig.json` / `jsconfig.json` → `./*` (or `./src/*`).
   Without it the `@/lib/utils` import fails at build, not at lint.
5. **`lucide-react`** — only needed by components that ship icons (dock, toolbar, carousel examples).

> On this machine npm resolves the registry over IPv6 with no route. Prefix every install:
> `NODE_OPTIONS=--dns-result-order=ipv4first npm i motion clsx tailwind-merge`

## Install a component

Three routes; prefer them in this order.

```bash
# 1. Offline / already vendored here — copy the source, zero network
cp <skill>/assets/components/text-effect.tsx <project>/components/motion-primitives/

# 2. Official CLI → drops into components/motion-primitives/, auto-installs deps
NODE_OPTIONS=--dns-result-order=ipv4first npx motion-primitives@latest add text-effect

# 3. shadcn registry → drops into components/ui/ (respects components.json aliases)
NODE_OPTIONS=--dns-result-order=ipv4first npx shadcn@latest add "https://motion-primitives.com/c/text-effect.json"
```

Route 3 only if the project already has a `components.json`. `npx motion-primitives@latest list`
prints every available component name.

## Non-negotiables when using these components

These override the library's defaults — apply them every time.

- **Respect `prefers-reduced-motion`.** None of these components do it on their own.
  Gate looping/decorative motion at the call site:
  ```tsx
  import { useReducedMotion } from 'motion/react';
  const reduce = useReducedMotion();
  return reduce ? <p>{text}</p> : <TextScramble>{text}</TextScramble>;
  ```
  For one-shot reveals (`TextEffect`), pass `speedReveal={999}` / skip the wrapper rather than
  leaving text invisible — never let reduced-motion produce blank content.
- **No hardcoded colors.** `TextShimmer` / `TextShimmerWave` ship zinc hexes as CSS custom
  properties — override with your tokens, don't fork the file:
  `className="[--base-color:var(--muted-fg)] [--base-gradient-color:var(--fg)]"`.
- **`children` must be a plain string** for `TextEffect`, `TextMorph`, `TextRoll`,
  `TextScramble`, `TextShimmer*`, `SpinningText`. Passing JSX silently breaks the splitter
  (`.split` on a non-string) — interpolate first. `TextLoop` is the exception: it takes an array
  of nodes.
- **`'use client'`** is already at the top of each file. In Next App Router keep it; the
  directive is inert but harmless in Vite/CRA/Remix.
- **Layout reservation.** `TextRoll` and `TextLoop` animate in absolutely-positioned layers —
  give the container a fixed height or `whitespace-nowrap` width so the surrounding layout
  doesn't jump on every tick.
- **Don't stack two effects on the same node.** Shimmer + scramble on one element fights over
  `color`/`backgroundImage`. Nest instead, or pick one.

## Two things that will bite on first install

Both verified against `motion` 13 + React 18 + TS strict.

**`spinning-text.tsx` fails to typecheck.** Its `BASE_TRANSITION` widens `ease: 'linear'` to
`string`, which motion 13's `Transition` type rejects. One-line fix in the vendored file:

```ts
const BASE_TRANSITION = { repeat: Infinity, ease: 'linear' } satisfies Transition;
```

**`AnimatedGroup` wraps every child in its own element.** It maps children through a
`motion.create(asChild)` wrapper, so your children are one level deeper than they look:

- A `col-span-2` on a child **never reaches the grid** — the wrapper is the grid item. Render
  anything that needs to span *outside* the group.
- Grid children stop stretching to equal height. Add `h-full` to each card, or rows go ragged.

Neither is visible in the JSX you write, and both look like a Tailwind bug until you read the
component source.

## Fast picks

| Want | Use |
|---|---|
| Headline reveals on mount, per word/char/line | `TextEffect` with `preset="fade-in-blur"` |
| Rotating word in a sentence ("build **fast/bold/weird**") | `TextLoop` |
| Same element, text swaps and letters slide to new spots | `TextMorph` |
| 3D flip-in per letter | `TextRoll` |
| Decoding / hacker terminal effect | `TextScramble` |
| Subtle "loading…" / AI-thinking sheen | `TextShimmer` |
| Playful per-letter wave sheen | `TextShimmerWave` |
| Text on a rotating circle (badge, seal) | `SpinningText` |
| Odometer / counter digits | `SlidingNumber` or `AnimatedNumber` |
| Staggered reveal of arbitrary children, not text | `AnimatedGroup` |
| Fire any of the above on scroll into viewport | wrap in `InView` |
