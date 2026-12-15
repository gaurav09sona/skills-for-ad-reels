# Dark and light themes

Choose one project theme and record it as `output.theme`. Keep that theme across the video unless the source itself requires a deliberate day/night or before/after contrast.

## Selection

- Use `dark` when the user does not specify a theme.
- Use `light` when requested, or when the visual depends on editorial maps, hand-drawn diagrams, technical blueprints, relationship networks, or clean product UI.
- Preserve semantic colors across themes: cyan/blue for structure, orange/gold for attention, green for success, and red for risk or a selected location.

## Theme tokens

| Role | Dark | Light |
|---|---|---|
| Canvas | `#0F172A` | `#F8F7F2` |
| Alternate canvas | `#0B1220` | `#FFFFFF` |
| Surface | `#1E293B` | `#FFFFFF` |
| Raised surface | `#243247` | `#F1F5F9` |
| Main text | `#F8FAFC` | `#1E293B` |
| Secondary text | `#94A3B8` | `#64748B` |
| Quiet line/grid | `#334155` | `#D8DEE6` |
| Primary structure | `#38BDF8` | `#168AAD` |
| Attention | `#F59E0B` | `#D97706` |
| Success | `#10B981` | `#15803D` |
| Risk/location | `#EF4444` | `#DC3347` |
| Optional purple | `#A855F7` | `#7C3AED` |

Set these as CSS custom properties on `<html data-theme="dark">` or `<html data-theme="light">`. Generated shapes should consume the variables instead of duplicating literal colors.

### Lieflat Mono treatment

When a scene records `templateRef: "lieflat:..."`, preserve the source Mono hierarchy instead of recoloring every series:

- Light uses paper `#F0EFEB`, ink `#1C1C1A`, and the installed grey ladder.
- Dark reverses paper and ink and uses the installed dark grey ladder.
- Use color outside the chart only when it carries a separate semantic warning, success, or location meaning.
- Do not add glow, gradients, glass, or decorative shadows to the Mono chart.

## Light-theme treatments

### Editorial and relationship diagrams

- Use warm white or off-white canvas with a very faint dot or square grid.
- Use multicolor nodes only when colors encode distinct people, categories, or states.
- Connect nodes with thin warm-grey lines and place short labels inside the nodes.
- Keep shadows soft and shallow; use size, position, and color before shadow to create hierarchy.

### Maps

- Use warm-white land, cyan or muted blue water, and thin blue-grey borders.
- Use one saturated red marker for the active location.
- Draw travel routes progressively; keep inactive geography quiet.
- Use zoom and pan only when they reveal location hierarchy.

### Product demonstrations

- Build a clean white browser, phone, or application surface.
- Use light-grey browser chrome, subtle separators, and a visible cursor or touch indicator.
- A neutral graphite stage or restrained colored rim may frame the white interface when the interface is the focal object.
- Highlight one operation at a time with cursor movement, focus rings, zoom, or state replacement.

### Hand-drawn and line work

- Use paper tints such as `#FDFBF7`, `#FCFAF2`, or `#FFF8F1`.
- Use charcoal, pencil brown, blueprint blue, or ink-red strokes.
- Add mild stroke wobble through fixed path variants rather than per-frame randomness.

## Contrast gates

- Main text must reach at least 4.5:1 against its immediate background.
- Large labels and thick diagram strokes must reach at least 3:1.
- Light-theme grid lines remain visible but quieter than connectors.
- Dark-theme glow must not erase stroke edges or reduce text clarity.
- Multicolor data scenes use a legend or direct labels when color alone is ambiguous.
