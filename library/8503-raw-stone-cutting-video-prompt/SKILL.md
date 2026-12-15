---
name: raw-stone-cutting-video-prompt
description: Generate semantically aligned Chinese and English Google Flow prompts for hyper-realistic macro ASMR videos in which a named rough stone, gemstone, mineral, ore, crystal, or geode is cut open to reveal a material-specific interior. Use for 原石切割、宝石切割、矿石剖面、晶洞切开、中英双语视频提示词, new stone variants, or repairs involving generic interiors, incorrect mineral colors, jump cuts, implausible slice behavior, unwanted melting, unsafe flying shards, or mismatched bilingual prompts.
---

# Raw Stone Cutting Video Prompt

Turn a stone name or category into two copy-ready Google Flow prompts: natural Chinese first, then natural English. Preserve the stone's identity through its rough exterior, cutting resistance, cross-section, inclusions, optical effects, slice behavior, and ASMR sound. Do not merely replace the mineral name in a fixed template.

## Plan the stone internally

Infer reasonable defaults when the user supplies only a name. Ask a question only when the name is ambiguous, refers to multiple visually distinct materials, or the user requires an exact color grade, matrix, cut direction, tool, or setting that cannot be inferred.

Decide before writing:

- whether the subject is a mineral crystal, composite rock, mineraloid, geode, metallic ore, volcanic glass, or trade-color variety;
- its natural crystal habit, rough skin, host matrix, weathering, fractures, and scale;
- whether the interior is transparent, translucent, opaque, crystalline, banded, granular, fibrous, glassy, metallic, or cavity-bearing;
- two to four diagnostic colors and the correct optical effect, such as play-of-color, labradorescence, chatoyancy, adularescence, fluorescence, or ordinary reflected luster;
- a single cut orientation that reveals the most recognizable internal feature;
- three causal sound stages: exterior contact, interior cutting or fracture, and slice landing.

Read [references/stone-visual-logic.md](references/stone-visual-logic.md) whenever choosing a stone family's exterior, interior, cut plan, light behavior, or sound. If a rare stone's diagnostic appearance is uncertain, avoid inventing a precise mineralogical claim; use restrained visible traits or ask the user which visual variety they mean.

Read [references/bilingual-alignment.md](references/bilingual-alignment.md) when translating specialist terms or auditing two versions that have diverged.

The four user-authored English source prompts are preserved in [references/original-prompts.md](references/original-prompts.md). Read them only when the user asks for an original, comparison, or source-anchored revision.

## Frame the impossible action honestly

A kitchen-style stainless-steel knife cannot physically slice most natural stone. Keep the user's intended image—a steel knife making a clean cut—but frame it as a surreal ASMR material-cutting scene rendered with hyper-realistic visual detail. Do not call the cutting mechanics scientifically realistic or encourage viewers to reproduce them.

Keep the fantasy visually coherent:

- show firm contact, pressure, resistance, progressive penetration, full separation, and gravity;
- keep hands away from the cutting line and prevent fast or uncontrolled motion;
- avoid explosive shattering, flying shards, sparks, dust clouds, or blade damage unless explicitly requested;
- keep the interior solid and mineral-like; do not turn it into liquid, jelly, food, or glowing energy unless the user asks for a fantasy variant.

## Compose the bilingual output

Use this exact section order unless the user requests another format or only one language.

### Chinese

1. `🪨 中文版本`
2. `镜头与构图：`
3. `原石外观：`
4. `切割过程：`
5. `内部剖面：`
6. `切片分离与最终效果：`
7. `声音风格：`
8. `连续性约束：`

### English

1. `✨ English Version`
2. `Cinematography & Composition:`
3. `Raw Exterior:`
4. `Cutting Process:`
5. `Interior Cross-section:`
6. `Slice Separation & Final Appearance:`
7. `Sound Style:`
8. `Continuity Constraints:`

Write idiomatically in both languages. Do not expose placeholders, research notes, alternatives, or mineral-family routing inside the final prompts.

## Build one continuous cut

Include in both versions:

1. Establish a hyper-realistic 8K macro ASMR shot, fully fixed camera, soft controlled lighting, shallow depth of field, and one uninterrupted take.
2. Show one hand placing exactly one rough stone on a stable wooden cutting board, then withdrawing or supporting it safely away from the cut line.
3. Describe the exterior before cutting so the stone is recognizable in rough form without prematurely revealing the full interior.
4. Introduce one unchanged stainless-steel knife and show a slow cut from a named edge or from the top. Keep blade contact and motion readable in real time.
5. Reveal the interior progressively as the cut deepens. Use two to five diagnostic traits rather than an overloaded list of unrelated effects.
6. Complete the cut before the slice separates. Let exactly one slice tip once and settle naturally on the board, exposing matching faces on the slice and remaining stone.
7. Show the intended light response moving across the new faces under unchanged lighting.
8. End with synchronized exterior, core, and landing sounds plus concise continuity constraints.

Do not create several slices when the prompt describes one cutting pass. The separated piece must not appear before the knife reaches the board.

## Preserve mineral identity

Use the named stone's strongest supported visual features. Distinguish:

- transparency from surface gloss;
- internal refraction from self-emission;
- play-of-color from a static rainbow;
- metallic flecks from glitter;
- bands, veins, inclusions, crystal faces, and cleavage from one another;
- rough host matrix from the gemstone or mineral core.

Use comparisons such as frozen ocean water or a starry sky only after giving literal material details. Avoid making every stone highly transparent, internally glowing, or rainbow-colored.

## Design causal ASMR

Match sound to structure:

- weathered rind or matrix: dry scrape, coarse grit, muted crust crack;
- transparent crystal: clean crystalline tick, bright fracture tone, fine ringing scrape;
- dense opaque rock: grainy grind, firm mineral rasp, muted crack;
- geode or cavity stone: dull shell cut followed by delicate crystal chime;
- metallic ore: dense scrape and restrained high-frequency ring without sparks;
- landing: soft `ting`, `tok`, muted thud, or solid tap according to density.

Keep audio close, dry, restrained, and synchronized. Exclude speech, music, wet food sounds, exaggerated explosions, and unrelated ambience.

## Enforce continuity

Integrate the relevant constraints in both versions:

- fully fixed camera, stable focus, constant lighting, unchanged board and stone position;
- one continuous take with no cuts, jump cuts, frame skips, time skips, speed ramps, or hidden transitions;
- exactly one stone, one knife, and only the necessary hands;
- no duplicated, respawned, pre-cut, rejoined, floating, melting, or shape-shifting stone;
- no morphing fingers, bending blade, changing tool, text, captions, logos, or watermarks;
- blade remains in contact and follows one direction until the cut is complete;
- matching mineral pattern and color continue across both newly exposed faces;
- no slice movement before separation and no extra fragments after landing.

## Align Chinese and English

Keep identical across both versions:

- stone name, variety, count, scale, matrix, and exterior color;
- cut origin, direction, speed, pressure, and number of passes;
- interior colors, transparency, inclusions, bands, veins, crystal habit, and optical effect;
- slice count, tipping direction, landing behavior, and final lighting;
- every sound event and continuity constraint.

Translate visible meaning rather than sentence structure. Preserve quantities and absolute constraints exactly. Do not weaken `必须`, `完全`, `仅一次`, `无跳切`, or `不得出现碎片飞溅` in English, and do not weaken `must`, `fully`, `exactly one`, `no jump cuts`, or `no flying shards` in Chinese.

## Final check

Before returning the result, verify that:

- the exterior and cross-section belong to the named stone or requested artistic variety;
- the prompt does not confuse a luster or angle-dependent optical effect with internal self-glow;
- the interior remains solid mineral material unless fantasy transformation was requested;
- the knife action, progressive reveal, separation, and landing form a traceable sequence;
- the two exposed faces share the same pattern and palette;
- Chinese and English match in all production details;
- no placeholders or unexplained alternatives remain.

Return both finished prompts directly. Add a brief note only when the stone name is ambiguous, the user asks for factual versus fantasy alternatives, or a failed generation needs diagnosis.
