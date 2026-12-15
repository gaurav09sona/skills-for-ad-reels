# Image handoff

Read the generated prompt draft, then adapt it to the inspected reference before handing it to the user. A seed string alone cannot establish a visual identity or the rights to use a character.

For a base request attach the approved subject reference; explain whether it defines identity, material, pose, or merely mood. For every row attach the approved base plus a layout guide if available. For a repair also attach the rejected row with the defect identified. Guides define spacing only; generated pixels must not reproduce grid lines or labels.

Give one request at a time, or a clearly ordered sequence if the user requests the full set. Each request must stand on its own: character lock, state/action, facing, pose count/order, no clipping/overlap, and original PNG return name. Ask for consistent scale and proportions, not guaranteed precise grid geometry. Background color must be absent from the character; choose it from the actual art, not a universal green/magenta default. Do not ask for an entire atlas in one image.

Base template:

> Based on attached image 1, create one complete small desktop character. Preserve the approved identity cues, palette and proportions; use the reference only for its assigned role. Keep the whole body and feet visible, with generous padding. Use a flat removable background color absent from the character, no text, scenery, ground shadow, or detached effects. Generate only the canonical character image, not an atlas. Return the original PNG for identity review.

Row template:

> Attached image 1 is the approved character and must lock identity, proportions, materials and colors. Image 2, if attached, is only a layout guide. Generate [N] distinct, ordered, full-body poses of [STATE / ACTION] left to right in one horizontal strip. [FACING AND LOOP SEMANTICS]. Keep scale consistent and leave separation and edge padding. Do not crop, overlap poses, copy guide marks, add text, scenery or detached effects. Use [REVIEWED BACKGROUND COLOR]. Return the original PNG named [STATE].png. We will extract and validate geometry afterwards.

For an existing Polly run preserve its actual yellow face, orange/red forehead, green body, colored wings/tail, curved dark beak and small feet. This is a sample identity, never a default for every user's pet.

Return handoff: original PNG, actual dimensions, prompt used, generation date, selected attempt and any known defect. Do not require private conversation logs. If an output lacks a pose or changes identity, keep it failed/pending and supply a repair prompt for that full row. Do not add or flip frames merely to match a count. Mirroring directional movement requires an explicit reviewed symmetry decision and must preserve temporal order.
