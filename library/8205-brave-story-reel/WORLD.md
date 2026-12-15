# World building — terrain, sky, trees, grass, rocks, buildings, vehicles, animals, light

Everything here is Three.js code, local and free: no Blender, no paid assets, no AI-generated imagery.

Proof sheets (regenerate after changes):
- `pnpm studio still lab-lineup 0,1` → `docs/trees.jpg`, `docs/animals.jpg`
- `pnpm studio still lab-world 1,3` → `docs/landscapes.jpg`

Code:

| file | what it has |
|---|---|
| `src/engine/three/flora.ts` | trees, forest, grass, rocks, wind |
| `src/engine/three/fauna.ts` | animals |
| `src/engine/three/stage.ts` | renderer, lights, camera, `box`, `stdMat` |
| `episodes/somnath-badgam/scenes/world.ts` | sky dome, terrain, mountains, houses, aircraft (copy and adapt) |
| `episodes/_lab/world.ts` | a complete working example of every piece below |

## 0. Scene skeleton (copy this)
```ts
const scene = new THREE.Scene();
scene.environment = roomEnv(getRenderer(env.width, env.height)); scene.environmentIntensity = 0.25; // soft fill
scene.fog = new THREE.Fog("#d8c4a0", 40, 900);            // colour = horizon colour; far < camera.far
scene.add(skyDome({ top, horizon, sunDir, sunColor }));   // world.ts — radius 1800, camera.far must be > 1800 (cam916 uses 2500)
scene.add(groundMesh, mountains(...), forest(...), grass(...), rocks(...));
scene.add(shadowLight("#ffd6a0", 2.6, sunPos, target, 14 /* shadow box half-size around the action */, 2048), new THREE.HemisphereLight(sky, ground, 0.55));
// per frame:
setWind(F / fps); actors.forEach(pose); camKeys(...); blit3D(ctx, scene, cam, W, H, exposure); post FX (grade, vignette, grain)
```
**Rules:**
- **Sizes are in metres.** A man is 1.8 m tall.
- **Build each world once, cached in a module variable.** Each frame you only pose and move things. Never rebuild geometry per frame.
- **Shadows:** the shadow light's box (`size`) only covers the action area; a small box gives sharp shadows. Distant forests can skip shadows.
- **Keep the action clear:** pass a `clear(x, z)` function to `forest`, `grass` and `rocks` so nothing grows through sets, paths or camera positions. Check the long-lens shots for blocking trees.

## 1. Trees (`flora.ts`)
```ts
import { tree, forest, grass, rocks, setWind, SPECIES } from "src/engine/three/flora.ts";
scene.add(tree("chinar", 11, "autumn", 1.2));                 // hero tree: species, seed, season, scale
scene.add(forest({ seed: 5, mix: [["poplar", 3], ["chinar", 1]], count: 140, season: "autumn",
  area: { x0: -90, x1: 90, z0: -220, z1: -12 }, ground: groundY, clear: (x, z) => Math.abs(x) < 4,
  rows: { every: 18, fraction: 0.5 } }));                      // half the trees snap to field-edge rows
```
**Species:**

| species | look / use |
|---|---|
| `chinar` | spreading crown; Kashmir; red in autumn |
| `poplar` | tall column; field edges, roads |
| `deodar` | flat drooping tiers; Himalaya |
| `pine` | taller, upturned tiers |
| `broadleaf` | neem / oak / banyan-ish |
| `palm` | coast, south India |
| `shrub` | low bush |
| `dead` | battlefield, drought, winter |

**Seasons:**
- `summer`: green.
- `autumn`: species colours.
- `winter`: deciduous trees go bare, conifers stay green.

**How a tree is grown (so you can make new species):**
1. **Trunk:** a tapered tube along a slightly random path. `gnarl` controls the jitter and `lean` the overall tilt.
2. **Branches,** recursively, per level L:
   - `branches[L]` children start along the parent from `startAt[L]`.
   - Each child is spaced around its parent by the **golden angle** (natural phyllotaxis).
   - Its angle off the parent is `angle[L]`, its length `length[L]` × the parent's, its radius `radius` × the parent's at the joint.
   - `upturn` bends branches skyward (+) or droops them (−).
   - **Conifers** put level-0 branches in whorls that shorten toward the top, which gives the cone shape.
   - **Palms** skip branches: a curved trunk plus arching frond strips.
3. **Leaves:** clusters of **crossed alpha-cut cards** on the outer twigs, using a generated leaf-cluster texture (broad, needle or frond).
4. **Why the canopy looks real, not like confetti:**
   - leaf normals are blended toward the **crown's spherical normal**, so the canopy shades as one soft volume;
   - inner leaves are darker (fake ambient occlusion);
   - colour jitters per card;
   - a slight back-light glow;
   - the bark is a generated texture.
5. **Wind:** leaves sway in the vertex shader. Call `setWind(F / fps, strength)` every frame. It is deterministic, and `strength = 0` means still air.
6. **Forests** build `variants` (default 3) trees per species and instance them (`InstancedMesh`) with random rotation and scale, so hundreds of trees stay fast.

**Make a new species:** copy a preset in `SPECIES` and change it:
- **Shape first:** `branches`, `angle`, `length`, `upturn`.
- **Then leaves:** `shape`, `size`, `perTwig`, `colors`.
- **Then bark.**
- **Check:** render `lab-lineup` frame 0 next to the 1.8 m man for scale.

**Tuning cheats:**
- *Too sparse:* raise `perTwig` or add a third branch level.
- *Leaves look like stickers in close-up:* smaller `size` and higher `perTwig`.
- *Too round or too blobby:* lower the level-0 `angle` (more upright) or raise `length[0]`.
- *Too symmetric:* raise `gnarl` and `lean`.

## 2. Ground cover, rocks, terrain
- **Grass:** `grass({ seed, count, area, ground, clear, colors, height })` gives instanced crossed blade cards with per-instance colour.
  - Palettes: autumn straw `["#a89050","#b8a060","#8a7a44"]`, green summer `["#5a6a3a","#6a7a44"]`.
  - Use 5–10k tufts within about 40 m of the camera only. Beyond that the ground texture is enough.
- **Rocks:** `rocks({ seed, count, area, color, size })` gives displaced, flat-shaded icosahedra.
- **Terrain** (`world.ts valleyGround`):
  - Use a `PlaneGeometry` with many segments.
  - Displace each vertex by `groundY(x, z)`, a sum of sines or noise kept nearly flat near the action.
  - Colour vertices with field patches.
  - Always place things at `groundY(x, z)`.
- **Mountains** (`world.ts mountains`): ring(s) of displaced cones far away (300–450 m) with a snow cap (vertex colour by height). Let fog fade them.

## 3. Sky and atmosphere
- **Sky dome** (`world.ts skyDome`): a back-faced sphere with a gradient from top to horizon plus a sun glow toward `sunDir`.
- **Time of day:** change sun colour and height, hemisphere colours, fog colour and the sky uniforms together (see `valleyTime` in `somnath-badgam/scenes/shots.ts` for a day and dusk pair).

  | time | sun | sky | fog |
  |---|---|---|---|
  | dawn | low warm sun from the east | pale blue/pink | — |
  | noon | high white sun, intensity 2.6 | — | short |
  | dusk | sun at about 7° elevation, `#ff9a5a` | dark violet top | orange fog |
  | night | — | — | dark blue ambient + point lights, or moon direction `#9db8ff` |

- **Fog:** its colour must match the sky's horizon colour, or there's a visible seam.

## 4. Buildings, props, vehicles, aircraft (procedural primitives)
- **Method:** build a `THREE.Group` from `box()`, `CylinderGeometry`, `ConeGeometry` and `stdMat(color, roughness)`. Give each building a seed and vary its size and colour with `hash01(seed, k)`.
- **Examples in `world.ts`:**
  - `house` (mud brick, wooden band, balcony, pitched roof, dark windows);
  - `berm`;
  - `tent`;
  - `clothPanels`;
  - `dakota` (a generic twin-engine transport, nose +z, propeller discs named `prop` so the shot can spin them).
- **Making them read as real:**
  - **Silhouette first:** get the proportions right from the researcher's references.
  - Add 2–3 secondary shapes: trim, roof overhang, windows.
  - Keep roughness high (0.8–0.95) and avoid pure black or white.
  - Let fog and grade sit everything in the same air.
- **Vehicles:** box chassis, cylinder wheels (rotate them by distance / radius), cab, canvas top. Keep pieces named so shots can animate them (wheels, doors, rotors).
- **Never copy** a real manufacturer's logo, and never copy a specific copyrighted vehicle or building design. Make generic, period-plausible shapes.

## 5. Animals (`fauna.ts`)
```ts
import { loadAnimals, createAnimal } from "src/engine/three/fauna.ts";
const animals = await loadAnimals(env.assetBase);              // in the composition's setup(), next to loadHumanKit
const horse = createAnimal(animals, "Horse", { tint: "#d8c8b0" });
horse.root.position.set(x, groundY(x, z), z); horse.root.rotation.y = Math.atan2(vx, vz);   // faces +Z like people
horse.pose("Walk", t);                                         // clips: Idle, Walk, WalkSlow, Run, Jump, Death
```
- **Animals available:** Cow, Horse, Llama, Pig, Pug (dog), Sheep, Zebra. They come from CC0 Quaternius "Farm Animals Animated" FBX (`assets/licensed/quaternius-animals`), loaded with Three.js `FBXLoader` and rescaled to real heights (`ANIMAL_HEIGHT`).
- **Style:** low-poly. Use them at mid or long distance (herds in a valley, a horse at a farmhouse, a dog trotting beside a patrol). Avoid close-ups, or soften them with depth of field, fog or grade.
- **Movement:** move `root.position` yourself, the same as with people. Ground speeds:

  | gait | speed |
  |---|---|
  | horse walk | ≈ 1.6 m/s |
  | horse run | ≈ 7 m/s |
  | sheep walk | ≈ 0.8 m/s |
  | dog run | ≈ 4 m/s |

- **Herds:** 10–40 animals with offset clip times (`t + i * 0.37`), loose clumps rather than a grid, all facing roughly the same direction, with a few grazing (Idle).
- **More species:** find a **CC0** pack (Quaternius on itch.io: `lowpoly-animated-animals`; also `animated-lowpoly-dinosaurs`, `lowpoly-animated-fish`).
  1. Download it the way CHARACTERS.md §6 describes.
  2. Extract the FBX or glTF only, never the .blend files.
  3. Record the source and sha256 in that folder's `manifest.json`.
  4. Add the kind to `ANIMALS` and `ANIMAL_HEIGHT`.
  5. Check it on `lab-lineup` frame 1.
- **Procedural animals** (when no model fits: birds in the sky, fish, insects): build them from primitives and animate them in code. A bird is two wing quads flapping by `sin(t·8)` along a path. Flocks follow boids-lite (cohesion and alignment plus noise).

## 6. Light and look (what makes it feel real)
- **One strong key** (the sun) **plus soft fill:** hemisphere light and environment intensity 0.2–0.4. Use rim light from behind for silhouettes.
- **Atmospheric depth:** use fog every time. Distant layers lose contrast and take the horizon colour.
- **Grade in 2D after `blit3D`:** `grade` (tint), `vignette`, `grain` and `driftSmoke` (fx.ts / fx3d.ts). Use the same grade across a sequence so every shot matches.
- **Quality:**
  - 3D supersampled 1.5× (`setSupersample`);
  - shadow map 2048–4096;
  - `castShadow` on hero objects only;
  - avoid pure-black shadows (raise the hemisphere light);
  - for 9:16, keep important things in the middle 80%.

## 7. World QC
1. Render half-scale stills of every setup: `pnpm studio still <comp> <frames> --scale 0.5`.
2. Check:
   - no trees or rocks through people, paths or sets;
   - nothing floating (everything at `groundY`);
   - fog colour matches the horizon;
   - no black sky (camera.far ≥ 2500);
   - scale reads right next to a 1.8 m person;
   - wind moves only leaves;
   - the long-lens and drone shots aren't blocked by foreground trees.
