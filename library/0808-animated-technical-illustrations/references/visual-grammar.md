# Visual grammar

## Semantic tokens

Define a small palette using CSS custom properties. Assign colors by meaning before drawing. Useful categories include actor, compute, storage, network, control, warning, and neutral structure. A chapter may use only a subset.

Never use a semantic color merely because it looks balanced. If the legend says orange means “network,” an orange software framework falsely claims network ownership.

## Geometry

- Use boxes for bounded components or states.
- Use containers for scope, ownership, or physical boundaries.
- Use solid arrows for required flow.
- Use dashed arrows for optional, asynchronous, or conceptual relationships, with a label.
- Use loops only when the process truly repeats.
- Show alternate branches with an explicit “or,” decision, or configuration label.
- Use matrices, cells, or particles only when granularity or movement matters to the explanation.

Do not draw an arrow through a component unless the payload actually enters it. If an edge branches to several alternatives, every branch needs a visible endpoint.

## Progressive reveal

Start with enough context to orient the viewer. Reveal causes before effects. Keep introduced structure faintly present so the audience can build a mental model.

Use three motion families:

1. **Reveal:** opacity plus a small translation for a newly introduced object.
2. **Transfer:** a packet moving along the active connector.
3. **State:** fill, outline, counter, or text changes when data persists or status changes.

Keep chapter timing subordinate to the presenter. Default beats around 1.5–2.5 seconds, but always supply step and scrub controls. Never encode a performance claim in visual duration.

## Typography and density

- Make the chapter title a claim, not a category label.
- Keep node titles short and noun-based.
- Put operational detail in a subtitle or inspector.
- Ensure diagram labels remain readable at presentation distance.
- Prefer one strong formula or number to a field of tiny text.
- Mark example numbers as illustrative beside the number, not only in a modal.

## Special visuals

Extend the starter renderer when the explanation needs a domain-specific view: matrices, timelines, maps, plots, layered anatomy, state machines, or trees. The custom visual must still bind its visible states to the same beat model and accessibility description.
