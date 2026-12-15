# V4 expression and wardrobe system
Use this when the pipeline cannot generate enough expressive variety or all characters wear the same structure.

## Expression system requirement
Build expressions as a system, not single faces. Support expression presets that can work across multiple character families with adjustable feature placement.

### Minimum expression library
- neutral
- happy smile
- laugh
- surprised
- worried
- scared
- angry
- sad
- determined
- embarrassed
- confused
- sleepy
- mischievous
- crying
- shout / panic

Each expression should define:
- brow rotation / height
- eye open amount
- pupil direction
- mouth width / openness / curvature
- cheek tint or squish when relevant
- optional tears / sweat / blush / stress marks

## Wardrobe system requirement
Characters must come from a wardrobe library, not one base jacket.

### Minimum wardrobe categories
- t-shirts
- hoodies / jackets
- dresses / skirts or equivalent feminine-coded options
- schoolwear / casual uniforms
- pants / shorts / leggings variants
- footwear variants
- accessories: glasses, hats, ribbons, bags, watches, earrings, scarves, hijab, fishing gear, etc.

Wardrobe should change silhouette, not only texture.

## Family-specific wardrobe cues
- children: simpler shapes, playful accessories
- teens: trendier layered looks
- adults: more grounded silhouettes
- elders: distinctive garments and props

## Technical strategy
- build face controls as parameterized presets
- separate brows, eyes, pupils, mouth, blush/tear overlays
- use a wardrobe slot system: torso top, lower body, footwear, accessory A/B/C
- keep UV/material organization reusable

## Rejected patterns
- every character uses same jacket cut
- every smile uses the same mouth mesh regardless of head scale
- no posture/personality differentiation
- accessories exist but do not alter silhouette

## Acceptance rule
A group shot with 5–8 characters should not feel like clones. Variation must be readable from a medium shot in vertical format.
