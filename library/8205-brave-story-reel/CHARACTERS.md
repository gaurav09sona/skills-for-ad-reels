# Characters — the cast library and how to build people

This file is self-contained. Any coding agent can follow it.

- **Picking people:** §1.
- **Adding or changing people:** §2 onward.
- **Posing and blocking:** [POSING.md](POSING.md).

Reference sheets (regenerate after any change with `pnpm studio still lab-cast 0,1`):
- `docs/cast-bodies.jpg`: every library person, full body.
- `docs/cast-faces.jpg`: face close-ups.

## 1. Pick people from the library (most stories need only this)
```ts
import { castLook, dress } from "src/engine/three/wardrobe.ts";
import { createActor } from "src/engine/three/actor.ts";

const hero = createActor(kit, castLook("OFF-1", { cast: "left" }));        // library person + story override
const men  = ["INF-2", "INF-4", "INF-6"].map((c) => createActor(kit, castLook(c)));
const crowd = [11, 12, 13, 14].map((id) => createActor(kit, dress("villager", id)));   // any role, any new id
```
- The library is **36 coded people** in `CAST_LIBRARY` (`src/engine/three/wardrobe.ts`). Codes never change. Append new people; don't renumber.

  | code | role | count |
  |---|---|---|
  | INF-1..8 | infantry | 8 |
  | OFF-1..3 | officer | 3 |
  | PIL-1..2 | pilot | 2 |
  | AIR-1 | ground crew | 1 |
  | MED-1 | medic | 1 |
  | NAV-1..2 | navy | 2 |
  | ENM-1..4 | irregular enemy | 4 |
  | CIV-1..3 | townsmen | 3 |
  | VIL-1..3 | villagers | 3 |
  | ELD-1 | elder | 1 |
  | WOM-1..6 | women | 6 |
  | NUR-1..2 | nurses | 2 |

- **Unlimited extras:** `dress(role, id)` with any new number. The id deterministically fixes face shape, skin tone, height, hair and facial hair, so person 7 looks the same in every shot and every episode.
- **Hero:** pick a library face, then override what the research says. Example: `{ hair: [...], moustache: 0, stubble: 0.1, face: {...} }` to match the real person's look in broad strokes. **Never model a real person's likeness.** The real face appears only in the licensed photo at the reveal.
- **Same role, many people:** different ids. **Same person across scenes:** the same code or id everywhere.
- **Labels:** `describe(look)` prints a plain description (skin, facial hair, hair, cut). It is generated from the Look, never hand-written.

## 2. What a person is made of (architecture)
```
assets/licensed/quaternius/          CC0 (Quaternius). See manifest.json for sources and hashes
  char/Superhero_Male_FullBody.gltf     male body, 1.81 m, faces +Z, metres
  char/Superhero_Female_FullBody.gltf   female body, 1.77 m, SAME skeleton bone names
  hair/*.gltf                           Hair_Buzzed, Hair_SimpleParted, Hair_Beard, Hair_Long, Hair_Buns,
                                        Hair_BuzzedFemale, Eyebrows_Regular, Eyebrows_Female (rigged to the Head bone)
  UAL1_Standard.glb                     43 mocap clips on the same skeleton (both bodies)
src/engine/three/kit.ts       loadHumanKit(): loads both bodies, all hair, all clips once
src/engine/three/actor.ts     createActor(kit, look): clone body → clothing shader → face → hair → headgear → prop
src/engine/three/wardrobe.ts  dress(role, id), CAST_LIBRARY, castLook(code), describe(look)
episodes/_lab/cast.ts         the cast sheet (lab-cast): one scissored camera per person
```
`Look` (all optional except shirt, trousers, boots):

| group | fields |
|---|---|
| body | `body: male\|female`, `scale` (height ×), `skinTint` (multiplies the skin texture: `#ffe6d6` lightest … `#7a5a48` darkest) |
| face | `face: number` (seed) or `{head, cheek, jaw, chin, chinFwd, nose, noseWidth, brow, fullness, length, width}`, each −1..1 |
| hair | `hair: HairStyle[]`, `hairColor`, `stubble 0..1`, `moustache 0..1` (painted on the skin) |
| clothes | `shirt`, `trousers`, `boots`, `sleeves: full\|rolled`, `top: shirt\|tunic\|kurta`, `legs: trousers\|shorts\|skirt`, `feet: boots\|sandals\|bare`, `pattern: plain\|stripes\|check` + `patternColor`, `vest` (waistcoat / Nehru jacket colour), `scarf` (dupatta / sash colour), `belt`, `webbing` |
| headgear | `headgear: none\|beret\|cap\|helmet\|brodie\|flyhelmet\|headwrap\|turban` + `headgearColor`, `headgearColor2` |
| gear | `prop: none\|rifle\|bren\|kukri\|knife`, `cast: left\|right` (+ `sling`) |

## 3. How clothing works (one body mesh, no separate garments)
1. **Zones.** Every vertex gets a zone from the bones that move it (`addZones`): head, neck and hands are skin; spine, clavicles and arms are shirt; pelvis, thighs and calves are trousers; feet are boots. Each vertex also gets a `part` attribute (lower arm, calf, foot, thigh, upper arm) so cuts can be switched in the shader without new geometry.
2. **Anatomy removed under cloth.** Taubin smoothing of cloth-zone vertices (`smoothCloth`) erases muscle definition. Then the vertex shader pushes cloth out along the normal (2 cm) for a loose fit.
3. **Fabric shader** (`clothMaterial`, `onBeforeCompile`): zone colour, then fold noise, weave and wear, a procedural fold bump, matte roughness, and blood patches (`setBlood`).
4. **Cuts in the vertex shader:**
   - short sleeves = lower arm becomes skin;
   - shorts or skirt = calves become skin;
   - bare feet = feet become skin;
   - tunic or kurta = trouser-zone vertices above the hem height (0.68 m / 0.42 m) take the shirt colour.
5. **Details in the fragment shader** (bind-space coordinates, so they stick to the body when it moves):
   - stripes and check on the shirt;
   - vest = torso-only shirt area (|x| < 0.19 m, not arms);
   - scarf = a diagonal band across the chest;
   - sandals = straps over skin.

**Limits** (be honest in reviews): garments can't flare. A kurta, skirt or sari reads as fitted cloth, not draped fabric. Loose robes and saris need real garment meshes (§6).

## 4. How faces work (unique face per person, same mesh)
- **Head weight.** Each head-attached mesh (body, eyes, brows, hair) gets a `headW` attribute: its skin weight to the `Head` bone (`ensureHeadWeight`).
- **Deformation.** One GLSL function (`FACE_VS`) deforms bind-space vertices before skinning, in face coordinates. The origin is at eye level (`Head` bone bind Y + 0.1 m) and `u` = (y − eyeY) / 0.1 m, so the chin is about −1.1 and the crown about +1.
  - Gaussian bands select regions: cheekbones, jaw, chin, nose, brow, cheeks.
  - The sliders scale or offset them: jaw width, chin length and projection, nose length and width, brow ridge, cheek fullness, lower-face length, head width, head size.
- **Everything moves together.** The *same* function runs on the eyes, brows and hair, so they stay attached to the reshaped face.
- **Seeded faces.** `faceFromSeed(seed)` gives deterministic slider values. `dress()` uses seed `1000 + id·7.31`.
- **Facial hair** is painted on skin in the fragment shader: a stubble mask on the jaw and chin, a moustache mask on the upper lip, in `hairColor` with fine noise. A full beard uses the `Hair_Beard` mesh.
- **Hair under headgear.** Styles that would poke through (Long, Buns, SimpleParted) are skipped automatically when headgear covers the head.

**To tune a face:** pass explicit sliders, e.g. `face: { jaw: 0.6, nose: -0.3, length: 0.4 }`. Check it on `lab-cast` frame 1 and keep every value in −1..1. Past that the mesh distorts.

## 5. Headgear and props (procedural, bone-attached)
- **Headgear** is built in `headgear()` from Three.js primitives, parented to the `Head` bone. Head-local frame: +Y up the skull, +Z out of the face, crown at about y 0.19.
- **To add a new one:** add a branch that returns a Group. Add the name to the `Headgear` type. If it covers the hair, add it to the `covered` list in `createActor` and in `describe()`.
- **Long guns** live in the torso frame and are held by IK. See POSING.md §2.
- **Knives and kukris** sit in `hand_r` (local +Y runs down the fingers).

## 6. Recipes for extending
- **New role:** add a `case` in `dress()` with colours, cut, headgear and prop. Append coded entries to `CAST_LIBRARY`, re-render `lab-cast` and update the docs jpgs.
  - Women's roles go in `FEMALE_ROLES`. Any role can be female with `{ body: "female" }`.
- **New period or uniform:** get colours and headgear from the researcher's period notes, then make it a role (e.g. `infantry1971`).
- **New hair:** drop a CC0 glTF rigged to `Head` into `hair/`, add its name to `HAIR_STYLES` in kit.ts and a pool in wardrobe.ts. Record its source and hash in `manifest.json`.
- **New body:** it must use the **same skeleton bone names** as the Universal Animation Library (`pelvis`, `spine_01..03`, `neck_01`, `Head`, `clavicle_l/r`, `upperarm_*`, `lowerarm_*`, `hand_*`, `thigh_*`, `calf_*`, `foot_*`, finger bones). Then:
  1. Add it to `bodies` in kit.ts.
  2. Name its skin material `MI_Superhero_*`, or extend the regex in `createActor`.
  3. Measure its head (eye height relative to the `Head` bone) and check the face bands on `lab-cast`.
- **Real draped garments** (sari, robe, greatcoat skirt): model a separate skinned mesh bound to the same skeleton (a bound copy like the hair). Bind its vertices to thigh, pelvis and spine weights. This is not built yet.

### Getting the asset packs again (free, CC0, from itch.io)
1. GET `https://quaternius.itch.io/universal-base-characters` (and `.../universal-animation-library`). Read `csrf_token` from the page.
2. POST `/<slug>/download_url` with `csrf_token`. This returns `{url}`, the download page.
3. GET that page and read its new `csrf_token` and the `data-upload_id`.
4. POST `/<slug>/file/<upload_id>` with that token. This returns `{url}`, a signed file URL that expires in 60 s. Download the zip immediately.
5. Bodies are under `Base Characters/Godot - UE/` and hair under `Hairstyles/Rigged to Head Bone/glTF (Godot -Unreal)/`.
6. Put each download in its own new empty folder and run any Python on it with `-I`.

## 7. Character QC (before using people in a story)
1. Run `pnpm studio still lab-cast 0,1` and look at both sheets.
2. **Faces:** no two people in the same shot look like twins. Vary at least one of: skin, facial hair, hair, face length or jaw.
3. **Hair:** nothing pokes through headgear.
4. **Clothing:** no bare-skin bands where cloth should be.
5. **Roles:** each role reads at phone size (POSING.md §6).
6. **Women:** body `female`, female eyebrows, no stubble. Costume follows the research, not stereotype.
7. **Close-ups:** check the hero's face at the episode's closest lens. If the face looks stretched, pull the sliders back toward 0.
