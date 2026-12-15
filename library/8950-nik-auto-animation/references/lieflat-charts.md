# Lieflat Charts integration

Use this library when a scene's evidence is quantitative, ranked, temporal, proportional, relational, or funnel-shaped. The source project is [Lieflat Charts](https://github.com/larashero3-dotcom/lieflat-charts).

## Scope and license

- When Lieflat Charts is installed locally, read its `SKILL.md`, then `catalog.md`, before selecting a template.
- Open the exact source block in its `templates/` folder after selecting a template. If it is not installed, use the shortlist below and recreate only the documented motion grammar.
- The source uses PolyForm Noncommercial 1.0.0. Follow that license for any Lieflat-derived material and read this repository's `THIRD_PARTY_NOTICES.md`.
- Record the selection as `scene.templateRef`, such as `lieflat:F2`.

## Selection for B-roll

Preserve Lieflat's data contract and composition, but select its reading speed from the available scene time:

- Under 3 seconds: prefer Glance templates with one immediate comparison, rank, counter, or trend.
- 3–7 seconds: prefer Lupi Basics; reveal the familiar chart silhouette first, then its countable units.
- Over 7 seconds: consider Lupi Editorial when individual records, annotations, or relationship structure are the point.
- Use interactive B templates only when the relationship or path itself is the claim. Script the interaction for capture mode.

Audit at least three honest candidates across Lupi Editorial and Basics when the scene allows it. A short scene, dashboard claim, rank race, or live stream may use Glance directly; record why its faster reading speed is necessary.

## Motion-first shortlist

| Ref | Template | Best use in B-roll | Motion signature |
|---|---|---|---|
| `lieflat:F2` | Hairline Line | short time series | baseline, path draw, daily dots, peak labels |
| `lieflat:F3` | Hairline Area | dense time series | hairlines rise, contour draws, peak resolves |
| `lieflat:F4` | Tick Donut | 100% composition | 100 radial ticks reveal clockwise |
| `lieflat:F9` | Rung Waterfall | increase/decrease decomposition | steps build in causal order |
| `lieflat:F11` | Tick Gauge | progress to target | ticks count up and endpoint locks |
| `lieflat:F12` | Dumbbell Queue | before/after by category | old points, connectors, new points |
| `lieflat:L2` | Dot Cascade | ranked countable units | columns cascade, totals land last |
| `lieflat:L5` | Radial Convergence | many records into themes | rim records route into hubs |
| `lieflat:L10` | Radial Patchwork | event time and magnitude | deterministic radial overlays accumulate |
| `lieflat:L13` | Hourglass Stream | staged conversion | record strips and threads narrow by stage |
| `lieflat:L14` | Hundred Field | 100% composition | one truthful dot per person or percent |
| `lieflat:L15` | Ballot Tally | independent survey percentages | one truthful tick per respondent |
| `lieflat:G9` | Scatter Morph | same entities, different views | positions and shapes morph between readings |
| `lieflat:G12` | Stagger Wave | 30–60 category distribution | bars cascade as a wave |
| `lieflat:G16` | Bar Race | rank changes over time | values interpolate and rows reorder |
| `lieflat:G17` | Dynamic Stream | live or rolling metric | deterministic window advances |
| `lieflat:G18` | Draw-in + Counter | cumulative growth | line draw and large number resolve together |
| `lieflat:B3` | Threads | multi-stage flows | paths draw, one route or bundle focuses |

All other codes in the installed catalog remain available: `L1–L15`, `F1–F12`, `G1–G18`, and `B1–B3`.

## Adapt the animation to Nik-auto animation

1. Preserve the template's data encoding, proportions, hierarchy, title logic, and main geometry.
2. Use the source Mono palette as a deliberate treatment:
   - light: paper `#F0EFEB`, ink `#1C1C1A`, seven grey levels;
   - dark: ink background with paper-colored marks and reversed grey levels.
3. Replace `obsReveal`, `setInterval`, `requestAnimationFrame`, ECharts autoplay, and independent CSS animation with the master GSAP timeline.
4. Translate Lieflat timings:
   - `quarticOut` → `power4.out`;
   - dot stagger → 8–15 ms per unit;
   - bar stagger → 80–130 ms per bar;
   - use restrained elastic motion only for `G12`.
5. Use `assets/lieflat-gsap-helpers.js` for dot, bar, line, counter, and deterministic bar-race motion. Copy or inline it into the project before bundling.
6. For `G9`, `G16`, and `G17`, compute the visible state from timeline progress. Never advance state from wall-clock time.
7. Keep generated values deterministic. Use the installed `MONO.rnd` formula or fixed source data; never use `Math.random()`.
8. Put `data-template-ref="lieflat:CODE"` on the scene's top-level SVG group.
9. If Chart.js or ECharts is necessary, keep its animation disabled and let GSAP or `seek(ms)` set the current data state. `bundle-html.mjs` can inline the approved CDN build.
10. Use system font fallbacks in the offline file. Do not depend on Google Fonts.

## Data integrity gates

- Length is proportional to value; bar charts start from zero.
- Area encodings convert value to radius with `sqrt`.
- One dot/tick represents the unit stated on screen.
- Percent compositions reconcile to 100; independent survey choices may exceed 100 only when explicitly labeled.
- Rank, period, units, and source labels remain truthful and legible.
- Repeated `seek(ms)` calls produce identical order, values, paths, and labels.
