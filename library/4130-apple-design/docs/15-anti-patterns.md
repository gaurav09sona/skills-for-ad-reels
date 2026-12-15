# 15 — Anti-Patterns: What Apple Never Does

← [SKILL.md](../SKILL.md)

Scan this before shipping. A single anti-pattern breaks the illusion faster than ten correct details build it. Each entry states the violation and the fix.

---

## 15.1 Typography

| Never | Instead |
|---|---|
| Apply one letter-spacing value to all sizes | Size-specific tracking: negative large, positive small |
| Set ALL CAPS without added tracking | +0.05 to +0.08em on all-caps |
| Use Light/Thin weights below 14pt | Minimum Regular 400 at 11–13pt |
| Use more than 2 typefaces (ideally 1) | SF Pro and its weights |
| Center-align body paragraphs | Left-align for scannability |
| Use a fixed gray hex for secondary text | Foreground color at reduced opacity |
| Use the same leading for headings and body | Tight for large, loose for small |
| Animate `font-size` or `font-weight` | Scale a container, or cross-fade pre-rendered weights |
| Let text run wider than ~75 characters | Constrain the column |

## 15.2 Color

| Never | Instead |
|---|---|
| Use red for emphasis | Red means "you might lose something." Use weight or accent. |
| Use more than one accent color for interaction in a view | One accent; semantic colors only when genuinely differentiating |
| Rely on color alone for state | Pair with icon, label, shape, or position |
| Use pure neutral gray backgrounds | Slightly cool-tinted (`#F2F2F7`, `#1C1C1E`) |
| Use pure `#000000` for dark-mode content surfaces | `#1C1C1E` and up; pure black only for the deepest base layer |
| Build rainbow or complementary gradients | Analogous or monochromatic |
| Assume pure `#FFFFFF` text is safe on colored fills | Check contrast; add slight warmth if clinical |
| Ship a gradient without grain in video | 1–3% grain to prevent banding |

## 15.3 Layout & shape

| Never | Instead |
|---|---|
| Use arbitrary spacing values | The 4/8pt scale |
| Let content touch the viewport edge | 16pt+ margins |
| Make a touch target smaller than 44 × 44pt | Extend the invisible hit area |
| Mix sharp and rounded corners in one group | Pick one for the group |
| Use inconsistent radii across a card grid | One radius per hierarchy level |
| Give an inner element a larger radius than its container | `inner = outer − padding` |
| Use borders where spacing would separate | Prefer whitespace to lines |
| Make section gaps the same as item gaps | Sections ≥1.5× item gaps |

## 15.4 Materials & depth

| Never | Instead |
|---|---|
| Stack a lighter material over a heavier one | Heavier = closer, always |
| Apply glass over a flat solid color | Material needs something behind it to be worth its cost |
| Use flat uniform fill and call it glass | Edge lightening + top specular + color bleed |
| Put brand color in the glass and text on top | Glass stays neutral; color lives on solid backing |
| Add a heavy drop shadow to a blurred toolbar | The material is the depth cue |
| Shadow text | Fix the contrast instead |
| Use a shadow darker than the element casting it | Lower the opacity |
| Use harsh, high-contrast, or side-lit shadows | Soft, downward, low-opacity, single overhead source |
| Use textured, patterned, or noisy backgrounds | Clean solids or smooth gradients |
| Stack 4+ large blurred surfaces | Budget 2–3; blur is the most expensive effect on screen |

## 15.5 Motion — UI

| Never | Instead |
|---|---|
| Animate `width`, `height`, `top`, `left`, `margin`, `padding` | `transform` and `opacity` only |
| Use `linear` easing for entrances/exits | Ease-out; `cubic-bezier(0.32, 0.72, 0, 1)` |
| Bounce an element that had no momentum | Damping 1.0 unless a flick/drag caused it |
| Lock input during a transition | All motion is interruptible |
| Restart an interrupted animation from its logical position | Read the live on-screen value |
| Hard-cut velocity to zero on reversal | Blend velocity through the re-target |
| Animate a diagonal as one spring | Independent X and Y springs |
| Grow a menu from its own center | `transform-origin` at the trigger |
| Enter from one direction and exit to another | Symmetric paths |
| Respond on release | Respond on press-down |
| Snap to the nearest boundary from the release point | Momentum-project, then snap |
| Hard-stop at a scroll boundary | Rubber-band with progressive resistance |
| Animate text with wobble/random effects | Slides, fades, counts |
| Skeleton loaders that don't match final dimensions | Zero layout shift |
| Show a loading indicator for <300ms operations | Show nothing |
| Ignore `prefers-reduced-motion` | Cross-fade fallback |

## 15.6 Motion — graphics & film

| Never | Instead |
|---|---|
| Apply UI spring parameters to a linear film piece | See [12 — Motion Graphics](12-motion-graphics.md) §1 |
| Leave motion blur off | 180° shutter, always |
| Start related elements on the same frame | Offset 2–6 frames |
| Animate three unrelated things at once | One idea per frame |
| Combine push-in + orbit + rack focus in one shot | One camera move per shot |
| Use symmetric ease-in-out on primary moves | 80/20 deceleration bias |
| Cut immediately after a beat lands | Hold 14–30 frames |
| Assemble a logo from particles | Mask wipe, blur resolve, or light sweep |
| Use spins, page curls, cube rotations, star wipes, glitch filler | Cut, dissolve, match cut, mask wipe, light sweep |
| Let a data bar overshoot its final value | Ease-out only on quantity-encoding properties |
| Ship a loop whose velocity doesn't match at the seam | Match value *and* velocity |
| Render everything in focus | Shallow DoF, f/2.8–f/5.6 equivalent |
| Use roughness 0 on glass | 0.05–0.15 |
| Put type on screen for less than its reading time | Reading clock starts when motion stops |
| Wall-to-wall sound design | Reserve accents for real beats |
| Autoplay aggressive motion without a reduced alternative | Ship a static or slow cut |

## 15.7 Interaction & content

| Never | Instead |
|---|---|
| Confirm non-destructive actions | Confirmations only for irreversible loss |
| Use vague nav labels ("Home," "More," "Stuff") | Specific, content-descriptive labels |
| Show every option at once and call it minimal | Progressive disclosure |
| Have two equally-weighted primary actions | One dominant focal point per screen |
| Label a control because its position is unclear | Fix the position |
| Hijack native scrolling | Respect platform scroll physics |
| Provide a gesture with no button equivalent | Every gesture has an alternative |
| Add an element that fails the subtraction test | Remove it |

## 15.8 The five-second audit

If you have time for nothing else:

1. **Is anything `linear`?** Fix it.
2. **Does anything bounce that wasn't flicked?** Fix it.
3. **Is any spacing off the 4/8 grid?** Fix it.
4. **Is color carrying meaning alone anywhere?** Fix it.
5. **Is there a touch target under 44pt?** Fix it.

---

**Prev:** [14 — Accessibility](14-accessibility.md) · **Back to:** [SKILL.md](../SKILL.md)
