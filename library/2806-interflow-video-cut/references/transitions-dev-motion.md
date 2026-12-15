# transitions.dev Motion Kit — ported component effects + handoffs

A library of polished micro-motions ported from **[transitions.dev](https://github.com/Jakubantalik/transitions.dev)**
(Jakub Antalík's 21 reusable CSS transitions) into this skill's GSAP `data-anim`
vocabulary. **Read this when you want a card's components to *animate like a
product UI*** — a number that flips in digit-by-digit, lines that rise with a
blur, a chip that pops, a checkmark that draws — instead of plain text + video.

## Why a port, not a copy (the one thing to understand)

transitions.dev ships **pure CSS** (`cubic-bezier` + `@keyframes`). This skill
renders through HyperFrames' **GSAP seek** engine — it captures frames by seeking
to absolute times, and **CSS transitions/animations are not seek-safe there** (they
drop frames or don't play). So we don't embed its CSS; we **translate its
choreography into GSAP `data-anim` declarations** that `build-timeline.py`
compiles deterministically. Its three signature curves map 1:1 onto the bundled
GSAP core eases (elastic/bounce/CustomEase are NOT bundled — don't reach for them):

| transitions.dev cubic-bezier | feel | bundled GSAP ease |
|---|---|---|
| `cubic-bezier(.22, 1, .36, 1)` | smooth ease-out (open/close, slide) | `expo.out` |
| `cubic-bezier(.34, 1.36, .64, 1)` | bouncy overshoot (badge pop) | `back.out(1.5)` |
| `cubic-bezier(.34, 3.85, .64, 1)` | strong bouncy (spring return) | `back.out(3)` |

The signature DNA of the whole collection is one combination — **blur + small
translate + micro-scale + tight stagger** — which is exactly the language this
skill's spring entrances already speak. The kit just adds named, reusable moves.

## Component effects (new `data-anim` kinds)

All are **seek-safe** (`fromTo` with explicit ends, finite repeats, transform/
filter/opacity/backgroundPosition only → overflow contract intact). Declare them
as `data-anim-*` attributes on a card element exactly like the existing kinds;
the generator compiles them. **Most need specific child hooks** (a `<span>`
structure) — that's how the stagger/crossfade targets its parts.

| kind | transitions.dev origin | use for | required card HTML | key params |
|---|---|---|---|---|
| `digit-flip` | number pop-in | a number/stat revealing | digits wrapped: `<span class="digit">9</span><span class="digit">9</span>` | `at`, `duration`, `stagger` |
| `lines-reveal` | texts reveal | a stacked list / multi-line block rising in | lines wrapped: `<span class="line">…</span>` (block each) | `at`, `duration`, `stagger` |
| `blur-swap` | text states swap | one emphasis word/phrase appearing in place | none (whole element) | `at`, `duration` |
| `badge-pop` | notification badge | a small chip / tag / label punching in | none (whole element) | `at`, `duration` |
| `check-draw` | success check | a ✓ / confirmation stroke + settle bob | element is an `<path>` (drawable) | `at`, `duration` |
| `icon-swap` | icon swap | crossfading two glyphs/icons | two children: `.icon-from` (leaving) + `.icon-to` (arriving) | `at`, `duration` |
| `shimmer` | shimmer text | a slow highlight band over a word (ambient) | gradient-clip CSS, see below | `at` (start) |
| `blur-in` | (icon/text family) | a soft unfocus→focus reveal | none | `at`, `duration` |

### `shimmer` — required card CSS

`shimmer` sweeps the element's `backgroundPositionX`; the element must paint its
text from a gradient and clip the background to the glyphs, else nothing shows.
Put this in the card's scoped `<style>` (recolor the band to `var(--accent-N)`):

```css
#shine {
  background: linear-gradient(100deg,
    var(--accent-0) 0%, color-mix(in srgb, var(--accent-0) 35%, #fff) 50%, var(--accent-0) 100%);
  background-size: 220% 100%;
  -webkit-background-clip: text; background-clip: text;
  color: transparent;
}
```

Then `<span id="shine" data-anim="shimmer" data-anim-at="0.6">关键词</span>`.
It loops (finite, sized to the comp, clipped to the card's window) — use it on
**one** word per card, not a paragraph.

### Choosing distance/blur/scale (transitions.dev spatial tokens)

If you hand-tune, stay inside the source's restrained token set: translate
4 / 6 / 8 / 12 / 30 px · scale 0.96–0.99 (subtle) down to 0.5 (pop) · blur
2 / 3 / 8 px · stagger ~0.04s. Bigger than this stops reading as "polished UI"
and starts reading as "AI motion soup".

## Card handoffs (new `transition` values)

Set on a card's `transition` field (governs its **departure**, like the existing
`cut` / `wipe`). The incoming card's `beat` still drives its entry; over the slip
overlap the pair reads as one gesture.

| transition | transitions.dev origin | feel | pair with next card |
|---|---|---|---|
| `page` | page side-by-side | outgoing card is pushed off-left + blurs — a slideshow push | a `settle`/`kinetic` beat so it slides in over the gap |
| `reveal` | panel close | outgoing card scales down + cross-blurs away, revealing the next underneath | any beat; reads as "this panel closed, here's the next" |

(Existing handoffs unchanged: `cut` = hard boundary, `wipe` = clip sweep,
`fade`/`slide`/absent = the silky slip-up + blur.)

## Content-driven defaults (the policy — requirement: every video shows this)

The kit is **the default surface, assigned by content** — not forced on every
element, not left dormant. When you draft cards (Step 6) and write them (Step 8),
reach for the matching effect by what the card *is*:

| the card's content is… | default effect to reach for |
|---|---|
| a number / stat / percentage | `digit-flip` (or `count-up` if the value should tick) |
| a list / enumeration / 罗列 | `lines-reveal` |
| a single emphasis word / 金句 fragment | `blur-swap` or `shimmer` (one word) |
| a label / tag / status chip | `badge-pop` |
| a confirmation / ✓ / "done" | `check-draw` |
| a before→after / this-not-that swap | `icon-swap` or two `blur-swap`s |
| a topic/chapter shift between cards | `page` (sequential) or `reveal` (drill-in) |

**Restraint still rules (恰到好处).** One primary component effect per card +
the card's beat; don't stack three. The goal is "every card has *one* crafted
motion moment", not "every element wiggles". A talking-head card where the face
is the point can stay calm — the kit serves the *graphic* cards. This satisfies
"每条片子都有这种呈现" without turning the film into motion soup.
