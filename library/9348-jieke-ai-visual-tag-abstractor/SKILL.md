---
name: jieke-ai-visual-tag-abstractor
description: Decompose reference images into evidence-grounded visual elements and turn those elements into distinctive bilingual catalogs or cinematic scene prompts for named IPs, without relying on proper nouns to carry visual meaning.
metadata:
  short-description: Decompose visual elements and write cinematic scene prompts
---

# JIEKE AI Visual Tag Abstractor

Use this skill for two connected tasks across any named IP:

1. **Visual element decomposition**: inspect reference images and turn visible characters, creatures, weapons, mounts, props, buildings, locations, and scene motifs into concrete, image-grounded visual anchors.
2. **Scene prompt writing**: combine those anchors into a cinematic Midjourney-style scene prompt with a clear subject, action, relationship, environment, and camera plan.

Warcraft III, the Three Kingdoms examples, and Chinese mythology examples are references for the method, not scope limits. The skill creates reconstruction guidance, not lore essays or claims of official affiliation.

## Choose the workflow

- If the user supplies images or asks for a symbol table, use **Workflow A: decompose**.
- If the user supplies an existing visual table or asks for a named scene prompt, use **Workflow B: compose**.
- If both are requested, complete Workflow A first and use its verified anchors as the input to Workflow B.

## Workflow A: decompose visible elements

1. Read the project's progress, blocker, coverage, evidence, and internal-list files before editing. Resume from the first unfinished stage.
2. Build or update lists for the requested classes. Record original name, category, affiliation or location, source, version, and whether the object has an independent visual model.
3. Use official text only to confirm names, categories, affiliation, story or campaign membership, and coverage. Use at least one image per object; cross-check a second angle, state, or scene image when available.
4. Record what is visibly confirmed. Describe whole-body or whole-structure evidence, silhouette, scale, materials, equipment, and environmental interaction. Do not inherit low-resolution rendering, animation-model artifacts, or the source artist's style. Avoid face-close-up language and facial-detail emphasis.
5. Keep evidence, inference, and creative narrative separate. Put unconfirmed names, versions, model differences, object boundaries, and visual details in `BLOCKED.md`. Put page URL, image URL, source type, image type, object mapping, and verification state in `image_evidence.md`; do not put links in the main catalog.
6. Write the catalog in the requested format. The standard bilingual order is:
   `Narrative Cue / 叙事性标识`, `Style / 画风`, `Tags / 标签`, `Theme / 题材`, `Color / 色彩`, `Scene / 场景`, `Form / 形态`, `Scale / 尺度`, `Distinctive Marks / 独特标识`, `Silhouette / 轮廓`, `Material / 材质`, `Equipment or Components / 装备或构件`.
7. Keep `Distinctive Marks` specific: at least three anchors that distinguish the object from its peers. Remove repeated wording from ordinary tags before shortening the narrative. Do not force a replaceable player-slot or faction color.

## Workflow B: compose scene prompts from anchors

Start from a visual anchor sheet, then choose one primary action. Every scene must answer four questions before styling:

- Who or what is the primary subject?
- What visible action is happening now?
- Who or what is affected, opposing, guiding, or reacting?
- What environmental change proves the action has an effect?

Use this five-dimension order:

1. **Subject & Setting / 主体与环境置景**: spatial position, subject hierarchy, action, relationship, environment, material details, and the visible result.
2. **Aesthetic / 美学调性**: a concrete genre or production mood, not empty praise words.
3. **Camera & Optics / 视听摄影与光学系统**: lens, aperture, camera height or movement, composition, depth, aspect ratio, whole-body or whole-structure visibility, and `no face close-up` when appropriate.
4. **Color & Light / 色彩光影**: physical light sources, contrast, palette, and the way light separates the primary subject.
5. **Post & Render / 后期渲染特效**: concise neutral production properties such as IMAX, ARRI ALEXA 65, UE5 PBR, HDR, film grain, haze, water, dust, or fire simulation.

### Hard rule: proper nouns never carry the image

Do not assume a model understands a person's name, weapon name, mount name, artifact name, building name, or place name as a visual description. A proper noun may remain as a short identity label, but it can never be the only description.

For every important named element, expand it into directly visible form. Allocate more words to elements that dominate the frame. The expansion should cover the relevant parts of:

- **Person**: body proportion, age impression, complexion or hair silhouette when visually useful, headwear, clothing layers, armor, signature tool or weapon, and current action.
- **Weapon or prop**: overall length relative to the body, shaft or handle, blade or head geometry, guard, socket, rings, tassel, engraving, color, wear, and how it is held.
- **Mount or animal**: species or body type, size, coat or scale color, mane, horns, wings, hooves or claws, tack, and motion.
- **Building or place**: massing, roof or spire geometry, door and window form, wall material, repeated motifs, landmark, and relation to the subjects.

Example rule: writing “关羽骑赤兔挥青龙刀” is insufficient. Write the visible person, mount, and weapon: a tall warrior with a vermilion face, long chest beard, blue headwrap and layered green robe; a large deep-crimson horse with a broad chest, short glossy coat, red mane and black hooves, dark leather bridle and saddle; a body-length pole saber with a broad upturned crescent blade, carved ridge, metal socket and red tassel. The same rule applies to 刘备、周瑜、吕布、的卢、方天画戟、双股剑 and every other named element. Do not treat those names as natural-language visual features.

### Prevent the catalog-collage failure

- Give one subject the dominant action and one visible consequence.
- Use spatial relations such as foreground, behind, across, beneath, approaching, shielding, colliding, or receding.
- Make secondary subjects react to the primary action instead of standing in a lineup.
- Let terrain, smoke, water, dust, fire, cloth, or debris respond to movement.
- Preserve full-body or medium-wide readability; avoid face close-ups unless the user explicitly needs a portrait.
- Keep narrative action and scene description complementary. The scene field describes the visible environment; the narrative cue describes the action and relationship.
- Do not copy a source image's low-resolution game or animation look. Use neutral cinematic production terms.

### Length and language

For bilingual records, pair Chinese and English items in the same order. Keep English character records and English scene prompts at or below 950 characters when that limit is requested. When shortening, remove repeated color, material, or generic mood wording before removing the narrative action or the expanded identity anchors.

Use the compact style label for catalog records: `超写实，UE5，IMAX，ARRI ALEXA 65` / `ultra-realistic, UE5, IMAX, ARRI ALEXA 65`. Scene prompts may add only concise neutral camera and render properties required by the five dimensions.

## Evidence, rights, and safety boundaries

- Reference images identify observable elements; they are not permission to reproduce a protected image pixel for pixel.
- Accessibility of an image does not grant reuse rights. Check copyright, license, site terms, publicity, brand, and trademark restrictions separately.
- Do not claim official affiliation, endorsement, or canon status for a creative scene arrangement.
- Do not request or preserve a recognizable living artist's personal style. Use neutral lens, material, lighting, rendering, and composition properties.
- Names, logos, emblems, distinctive costumes, settings, and character designs may remain protected. For public, commercial, advertising, game, or derivative use, review the rights holder's terms and obtain permission where required.
- This skill is not legal advice. When rights, source version, or transformation boundaries are unclear, record the issue in `BLOCKED.md`, keep the description generic where possible, and pause high-risk publication.

## Deliverables and validation

For a catalog project, normally deliver:

- `outputs/<visual_symbols>.md`
- `outputs/image_evidence.md`
- `outputs/coverage_audit.md`
- `outputs/BLOCKED.md`
- `work/PROGRESS.md`

For a scene-prompt project, deliver the requested Markdown prompt file and update the coverage audit and progress file. Validate counts, directory anchors, bilingual pairing, five dimensions, non-empty identity anchors, English length, and duplicate or collage-like records. Never create Excel, SQLite, SQL, or another database when the requested main file is Markdown.

Read [references/schema.md](references/schema.md) for the field templates, the two workflow checklists, and the proper-noun expansion examples.
