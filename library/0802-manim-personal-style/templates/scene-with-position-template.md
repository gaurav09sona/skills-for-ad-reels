# [Video Title] - Scene With Position

## Global Layout Assumptions
- **Frame Size**: width = [config.frame_width], height = [config.frame_height]
- **Aspect Ratio**: [e.g., 16:9]
- **Safe Margin**: [e.g., 0.5 units from each edge]
- **Coordinate Origin**: center (0, 0)
- **Overlap Policy**: [Allowed only when explicitly stated]

---

## Scene 1: [Scene Name]
**Frame**: width = [W], height = [H]
**Safe Bounds**: x in [-W/2 + m, W/2 - m], y in [-H/2 + m, H/2 - m]

### Objects
| Object ID | Description | Type | Anchor | Position (x, y) | Width | Height | Z | Notes |
|-----------|-------------|------|--------|-----------------|-------|--------|---|-------|
| obj_1 | [Short description] | [Text/Shape/Graph/etc.] | [center/ul/ur/ll/lr] | ([x], [y]) | [w] | [h] | [z] | [color, style] |
| obj_2 | [Short description] | [Text/Shape/Graph/etc.] | [center/ul/ur/ll/lr] | ([x], [y]) | [w] | [h] | [z] | [color, style] |

### Layout Checks
- **Boundary**: [List any object that exceeds bounds; otherwise "All within bounds."]
- **Overlap**: [List overlapping pairs; mark intentional vs accidental.]
- **Adjustments**: [If any, note old -> new position/size changes and rationale.]

---

## Scene 2: [Scene Name]
**Frame**: width = [W], height = [H]
**Safe Bounds**: x in [-W/2 + m, W/2 - m], y in [-H/2 + m, H/2 - m]

### Objects
| Object ID | Description | Type | Anchor | Position (x, y) | Width | Height | Z | Notes |
|-----------|-------------|------|--------|-----------------|-------|--------|---|-------|
| obj_1 | [Short description] | [Text/Shape/Graph/etc.] | [center/ul/ur/ll/lr] | ([x], [y]) | [w] | [h] | [z] | [color, style] |

### Layout Checks
- **Boundary**: [Results]
- **Overlap**: [Results]
- **Adjustments**: [Results]

---

[Add more scenes as needed]

## Open Questions / Decisions Needed
- [ ] [Any unresolved layout conflicts]
- [ ] [Any assumptions to confirm]
