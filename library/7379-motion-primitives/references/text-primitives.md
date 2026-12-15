# Text primitives — API

Props transcribed from source (`assets/components/*.tsx`). Defaults shown are the real defaults.
All durations/intervals/delays are **seconds**.

Import paths below assume the CLI location (`@/components/motion-primitives/…`); adjust to
`@/components/ui/…` if installed via the shadcn registry.

---

## TextEffect — reveal on mount

Splits a string into words / characters / lines and staggers them in. The workhorse: hero
headlines, paragraph reveals, sequenced copy.

```tsx
import { TextEffect } from '@/components/motion-primitives/text-effect';

<TextEffect as="h1" per="char" preset="fade-in-blur" className="text-5xl font-medium">
  Animate your ideas
</TextEffect>
```

| Prop | Type | Default | Notes |
|---|---|---|---|
| `children` | `string` | — | **Must be a plain string.** |
| `per` | `'word' \| 'char' \| 'line'` | `'word'` | `'line'` splits on `\n`; others split on whitespace |
| `preset` | `'fade' \| 'blur' \| 'fade-in-blur' \| 'scale' \| 'slide'` | `'fade'` | see table below |
| `as` | intrinsic tag name | `'p'` | `'h1'`, `'span'`, … (string tag, not a component) |
| `delay` | `number` | `0` | before the first segment (`delayChildren`) |
| `speedReveal` | `number` | `1` | divides the stagger — `2` = twice as fast |
| `speedSegment` | `number` | `1` | divides each segment's `0.3s` duration |
| `trigger` | `boolean` | `true` | flip to `false` to play the exit animation |
| `variants` | `{ container?, item? }` | preset | full override; your `staggerChildren`/`delayChildren` win over `speedReveal`/`delay` |
| `containerTransition` / `segmentTransition` | `Transition` | — | merged on top of the computed transitions |
| `segmentWrapperClassName` | `string` | — | wraps each segment (`overflow-hidden` for masked reveals) |
| `className`, `style`, `onAnimationStart`, `onAnimationComplete` | | | |

Stagger baseline before `speedReveal`: `char` 0.03, `word` 0.05, `line` 0.1.

| Preset | Item motion |
|---|---|
| `fade` | opacity |
| `blur` | opacity + `blur(12px)` |
| `fade-in-blur` | opacity + `y: 20` + `blur(12px)` — the good default for headlines |
| `scale` | opacity + `scale: 0 → 1` |
| `slide` | opacity + `y: 20 → 0` |

Accessibility is handled: the full string renders `sr-only` and every segment is `aria-hidden`
(for `per="word"` and `per="char"`). Don't add your own `aria-label` on top.

Sequencing two blocks — delay the second by hand:

```tsx
<TextEffect as="h1" per="char" preset="fade-in-blur">Motion Primitives</TextEffect>
<TextEffect as="p" per="word" preset="fade-in-blur" delay={0.5}>
  Beautiful components, ready to paste.
</TextEffect>
```

Masked line reveal:

```tsx
<TextEffect
  per="line"
  segmentWrapperClassName="overflow-hidden"
  variants={{
    container: { hidden: {}, visible: { transition: { staggerChildren: 0.2 } } },
    item: { hidden: { opacity: 0, y: 40 }, visible: { opacity: 1, y: 0 } },
  }}
>
  {'First line\nSecond line\nThird line'}
</TextEffect>
```

---

## TextLoop — cycle through phrases

```tsx
import { TextLoop } from '@/components/motion-primitives/text-loop';

<p className="inline-flex gap-1">
  Built for
  <TextLoop className="font-medium">
    <span>designers</span>
    <span>engineers</span>
    <span>tinkerers</span>
  </TextLoop>
</p>
```

| Prop | Type | Default |
|---|---|---|
| `children` | `React.ReactNode[]` | — (the one primitive that takes nodes, not a string) |
| `interval` | `number` | `2` |
| `transition` | `Transition` | `{ duration: 0.3 }` |
| `variants` | `Variants` | `y: 20 → 0 → -20` with opacity |
| `trigger` | `boolean` | `true` — `false` pauses on the current item |
| `mode` | `AnimatePresence['mode']` | `'popLayout'` |
| `onIndexChange` | `(index: number) => void` | — |
| `className` | `string` | applied to a `relative inline-block whitespace-nowrap` div |

The wrapper is `whitespace-nowrap`, so the widest phrase sets the width and following text
shifts on every tick. Fix with a fixed width or by putting the loop at the end of the line.

---

## TextMorph — letters travel between strings

Shared-layout morph: each character gets a `layoutId`, so common letters glide to their new
position instead of cross-fading.

```tsx
import { TextMorph } from '@/components/motion-primitives/text-morph';

const [label, setLabel] = useState('Copy');
<button onClick={() => setLabel('Copied!')}>
  <TextMorph as="span">{label}</TextMorph>
</button>
```

| Prop | Type | Default |
|---|---|---|
| `children` | `string` | — |
| `as` | `React.ElementType` | `'p'` |
| `transition` | `Transition` | spring `{ stiffness: 280, damping: 18, mass: 0.3 }` |
| `variants` | `Variants` | opacity in/out |
| `className`, `style` | | |

Matching is by lowercased character *and* occurrence index (`a1`, `a2`, …), scoped by `useId` —
so multiple instances on a page don't fight. Best on short strings that share letters
(Copy → Copied, Play → Pause); on long unrelated sentences it degenerates into a fade.
The container carries `aria-label={children}` and spans are `aria-hidden`.

---

## TextRoll — per-letter 3D flip

```tsx
import { TextRoll } from '@/components/motion-primitives/text-roll';

<TextRoll className="text-4xl font-bold">Motion Primitives</TextRoll>
```

| Prop | Type | Default |
|---|---|---|
| `children` | `string` | — |
| `duration` | `number` | `0.5` |
| `getEnterDelay` | `(i: number) => number` | `i => i * 0.1` |
| `getExitDelay` | `(i: number) => number` | `i => i * 0.1 + 0.2` |
| `transition` | `Transition` | `{ ease: 'easeIn' }` |
| `variants` | `{ enter: { initial, animate }, exit: { initial, animate } }` | `rotateX 0→90` / `90→0` |
| `onAnimationComplete` | `() => void` | fires when the last letter's exit layer lands |
| `className` | `string` | on a `<span>` |

Right-to-left roll: `getEnterDelay={(i) => (n - i) * 0.1}`.
Each letter renders three stacked layers (two absolute + one invisible spacer), so it must sit in
an inline context with room; don't put it inside `overflow-hidden` with a tight height.

---

## TextScramble — decode effect

```tsx
import { TextScramble } from '@/components/motion-primitives/text-scramble';

<TextScramble className="font-mono text-sm">ESTABLISHING UPLINK</TextScramble>
```

| Prop | Type | Default |
|---|---|---|
| `children` | `string` | — |
| `duration` | `number` | `0.8` — total scramble time |
| `speed` | `number` | `0.04` — seconds per frame (`steps = duration / speed`) |
| `characterSet` | `string` | `A–Za–z0–9` |
| `as` | `React.ElementType` | `'p'` |
| `trigger` | `boolean` | `true` |
| `onScrambleComplete` | `() => void` | — |
| …rest | `MotionProps` | spread onto the motion element |

The effect re-runs only when `trigger` changes — changing `children` alone does **not** re-scramble.
For a hover trigger, hold state:

```tsx
const [go, setGo] = useState(false);
<TextScramble trigger={go} onScrambleComplete={() => setGo(false)}
  onMouseEnter={() => setGo(true)}>Hover me</TextScramble>
```

Glyph-flavoured: `characterSet=":.=+*#%@"` reads more terminal than the alphanumeric default.
Spaces are always preserved, so the string never changes width.

---

## TextShimmer — sliding sheen

```tsx
import { TextShimmer } from '@/components/motion-primitives/text-shimmer';

<TextShimmer as="span" duration={1.5} className="text-sm [--base-color:var(--muted)] [--base-gradient-color:var(--fg)]">
  Generating response…
</TextShimmer>
```

| Prop | Type | Default |
|---|---|---|
| `children` | `string` | — |
| `as` | `React.ElementType` | `'p'` |
| `duration` | `number` | `2` — one sweep, loops forever |
| `spread` | `number` | `2` — multiplied by `children.length` for the highlight width in px |
| `className` | `string` | — |

Implemented as an animated `background-position` on a `bg-clip-text` gradient. Two knobs, both
CSS custom properties you set through `className` — never edit the file to recolor:

- `--base-color` — resting text color (default zinc-400 / zinc-500 dark)
- `--base-gradient-color` — the moving highlight (default black / white dark)

Long strings need a smaller `spread` (the highlight scales with character count).
It's `React.memo`'d, so an unstable inline `className` string is the usual cause of jank.

---

## TextShimmerWave — per-letter 3D wave

Same sheen idea, but each letter also moves in 3D.

```tsx
import { TextShimmerWave } from '@/components/motion-primitives/text-shimmer-wave';

<TextShimmerWave className="text-2xl font-medium" duration={1} spread={1}>
  Thinking it through
</TextShimmerWave>
```

| Prop | Default | | Prop | Default |
|---|---|---|---|---|
| `duration` | `1` | | `spread` | `1` (higher = tighter wave, shorter repeat gap) |
| `zDistance` | `10` | | `scaleDistance` | `1.1` |
| `xDistance` | `2` | | `rotateYDistance` | `10` |
| `yDistance` | `-2` | | `transition` | merged over the computed one |
| `as` | `'p'` | | `className` | — |

Same `--base-color` / `--base-gradient-color` overrides as `TextShimmer`.
Per-letter delay is `(i * duration / spread) / children.length`; the loop pauses
`(length * 0.05) / spread` between passes. Costly on long strings — one animated element per
character. Keep it to short labels.

---

## SpinningText — text on a circle

```tsx
import { SpinningText } from '@/components/motion-primitives/spinning-text';

<SpinningText radius={5} fontSize={1.2} duration={12} className="font-mono uppercase">
  {'open source • motion • primitives • '}
</SpinningText>
```

| Prop | Type | Default | Notes |
|---|---|---|---|
| `children` | `string` | — | pad with a trailing separator so the loop reads seamlessly |
| `duration` | `number` | `10` | one full rotation |
| `reverse` | `boolean` | `false` | |
| `radius` | `number` | `5` | in `ch` units |
| `fontSize` | `number` | `1` | in `rem` |
| `transition` | `Transition` | `{ repeat: Infinity, ease: 'linear' }` | |
| `variants` | `{ container?, item? }` | — | |

Letters are absolutely positioned from the center — give the parent explicit size and
`position: relative` room, or it will overlap neighbours.

---

## Numbers

**AnimatedNumber** — spring-interpolated, `toLocaleString`'d, `tabular-nums`.

```tsx
<AnimatedNumber value={count} springOptions={{ bounce: 0, duration: 2000 }} className="text-2xl" />
```
Props: `value: number`, `springOptions?: SpringOptions`, `as?` (`'span'`), `className?`.
Note `springOptions.duration` is **milliseconds** here (it's Motion's own spring config).

**SlidingNumber** — odometer, one rolling reel per digit. Needs `react-use-measure`.

```tsx
<SlidingNumber value={1234.5} padStart decimalSeparator="." />
```
Props: `value: number`, `padStart?: boolean` (`false`), `decimalSeparator?: string` (`'.'`).
No `className` — wrap it to style. Handles negatives and decimals.

---

## Composing

**Fire on scroll** — wrap in `InView` and drive `trigger`, or just let `InView` handle opacity:

```tsx
<InView viewOptions={{ once: true, margin: '0px 0px -100px 0px' }}
  variants={{ hidden: { opacity: 0 }, visible: { opacity: 1 } }}>
  <TextEffect per="word" preset="fade-in-blur">Revealed on scroll</TextEffect>
</InView>
```

**Stagger non-text children** — `AnimatedGroup` with `preset` one of
`fade | slide | scale | blur | blur-slide | zoom | flip | bounce | rotate | swing`:

```tsx
<AnimatedGroup preset="blur-slide" className="grid grid-cols-3 gap-4">
  {items.map((i) => <Card key={i.id} {...i} />)}
</AnimatedGroup>
```

**Reduced motion** — none of these check it. Gate at the call site:

```tsx
const reduce = useReducedMotion();          // from 'motion/react'
{reduce ? <h1>{title}</h1> : <TextEffect as="h1" per="char">{title}</TextEffect>}
```
