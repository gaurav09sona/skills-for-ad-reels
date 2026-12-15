# MAPS.md: 2D map views for reels

Maps are **flat 2D canvas drawings**, not 3D. They are made from real public geography data (coastlines, rivers,
lakes, towns, terrain shading). **Never** use screenshots, map tiles from Google/OSM/Mapbox, or AI images.

![map views](../../../docs/maps.jpg)

*Top row: `night` look. Bottom row: `archive` look. Columns: locator → journey → close-up.*

Working example: [`episodes/_lab/maps.ts`](../../../episodes/_lab/maps.ts). Copy it.
Preview it with:

```
pnpm studio still lab-map 100,215,400 --scale 0.5          # night look stills → output/stills/
pnpm studio still lab-map-archive 100,215,400 --scale 0.5  # archive look
npx remotion render src/remotion/index.ts lab-map output/lab/lab-map.mp4 --public-dir assets --gl=angle --scale=0.5
```

---

## 1. The rules (read first)

1. **No borders, ever.** No international, state or "line of control" lines. India–Pakistan–China borders are
   disputed; drawing any line takes a side. We draw land, coast, rivers, lakes, towns and terrain only.
   Every map shot carries the credit line `MAP: NATURAL EARTH · BOUNDARIES NOT SHOWN`, drawn by `drawMapCredit`.
   Close-ups that use detail terrain add SRTM to it (see §6).
2. **Real coordinates only.** Every point you place comes from the map data (`place(map, "Srinagar")`) or from a
   sourced coordinate written in the episode with a comment saying where it came from (Wikipedia article
   coordinates are fine). Never eyeball a position.
3. **Distances are computed:** `kmBetween(a, b)` and round to 10 km with "≈". Never type a distance by hand.
4. **Movement arrows are broad and say "approx."** A `drawAdvance` arrow shows *roughly where from*, at the
   scale of a valley or region. No unit positions, no tactical detail, no "here is exactly how they attacked".
5. **Short neutral English labels:** town names, river names, "Airfield", "Raiders (approx.)", a date and a
   one-to-three-word title. No sentences. Labels are design, not subtitles.
6. **Keep text in the safe area:** top 180 px, right 160, bottom 340, left 90 (1080×1920). `fitView` and the
   label helpers already respect it. Title sits top-left; credit sits just above the bottom safe zone.

## 2. The three shots every story uses

| shot | purpose | typical length | zoom (px per km) |
|---|---|---|---|
| **Locator** | "where in the world": subcontinent, highlight the region | 3–4 s | ~0.3–0.5 |
| **Journey** | "how they got there": route line from A to B with a plane/arrow head and a distance tag | 3–4 s | ~1–2 |
| **Close-up** | "the place itself": valley, town, airfield, river, broad approach arrow, scale bar, north arrow, inset | 4–6 s | ~5–10 |

Move between them with `viewLerp` (a smooth push-in), never hard cuts between zooms. Fade each shot's labels out
before the camera moves and the next shot's labels in after it settles. See the frame windows in `maps.ts`.

## 3. Files

| file | what it is |
|---|---|
| `src/engine/map.ts` | projection (`projectPoint`, `unprojectPoint`, `toScreen`), `drawMap` (sea, land, relief, rivers, lakes, coast), `drawCityMarker`. Re-exports everything in `mapkit.ts`. |
| `src/engine/mapkit.ts` | `loadMap`, `place`, `kmBetween`, `MAP_STYLES`, `viewLerp`, `fitView`, `at`, `drawRoute`, `drawAdvance`, `drawArea`, `drawPlace`, `drawTag`, `drawScaleBar`, `drawNorth`, `drawInset`, `drawMapTitle`, `drawMapCredit`, `paperOverlay` |
| `src/tools/build-map.ts` | builds `assets/generated/maps/south_asia.json` (land, coast, rivers, lakes, 347 places) from Natural Earth |
| `tools/build_relief.py` | builds `south_asia_relief.png` (shaded relief for the whole map, 1.6 km/px) |
| `tools/build_terrain.py` | builds sharp **detail terrain** (hillshade + height colours, 0.15 km/px) for one small region |
| `episodes/_lab/maps.ts` | the demo: all three shots in both looks |

Map data, already built and committed:

| asset | covers |
|---|---|
| `assets/generated/maps/south_asia*.json/png` | 52–102°E, 0–46°N: all of South Asia plus Afghanistan, Tibet, Myanmar and the Arabian Sea |
| detail terrain `kashmir` | 72.9–76.7°E, 32.4–35.4°N |

## 4. Using maps in an episode scene (copy this)

```ts
import { loadMap, place, kmBetween, MAP_STYLES, viewLerp, fitView, at, drawMap, drawRoute, drawPlace,
         drawTag, drawScaleBar, drawNorth, drawMapTitle, drawMapCredit, paperOverlay, type MapData } from "../../../src/engine/map.ts";
import { env4 } from "../../../src/engine/fx.ts";

const smoothstep = (a: number, b: number, f: number) => { const u = Math.max(0, Math.min(1, (f - a) / (b - a))); return u * u * (3 - 2 * u); };
let MAP: MapData | null = null;
export async function setupMapShot(env: RenderEnv) { MAP ??= await loadMap(env.assetBase); } // call from the composition's setup

// sourced points that are not in Natural Earth: say where the numbers come from
const BADGAM = { lon: 74.7256, lat: 34.0179 };   // Wikipedia "Battle of Badgam"

export function drawMapShot(ctx: CanvasRenderingContext2D, f: number, env: RenderEnv) {
  const map = MAP!, W = env.width, H = env.height, st = MAP_STYLES.archive;
  const A = place(map, "New Delhi"), B = place(map, "Srinagar");
  const content = { top: 470, right: 120, bottom: 420, left: 90 };            // below the title, above the credit
  const wide = fitView(map, [[66, 7], [93, 36]], W, H, 0, { top: 300, right: 40, bottom: 260, left: 40 });
  const close = fitView(map, [A, B], W, H, 60, content);
  const view = viewLerp(map, wide, close, smoothstep(0, 60, f));             // push in over 2 s

  drawMap(ctx, map, view, st);
  paperOverlay(ctx, W, H);                                                    // archive only; night uses vignette()
  drawPlace(ctx, at(map, view, W, H, A), "New Delhi", env4(f, 60, 75, 160, 175), { kind: "major", ink: st.ink, halo: st.halo });
  drawRoute(ctx, map, view, W, H, A, B, smoothstep(70, 130, f), { color: st.accent, headSize: 78, glow: "none" });
  drawTag(ctx, { x: 640, y: 1100 }, `≈ ${Math.round(kmBetween(A, B) / 10) * 10} KM BY AIR`, smoothstep(120, 135, f));
  drawMapTitle(ctx, "31 Oct 1947", "The airlift", env4(f, 10, 30, 160, 175), st);
  drawMapCredit(ctx, W, H, 0.7, st.ink);
}
```

`t` arguments are all **0..1 reveal amounts** (pure functions of the frame), so every helper animates itself:
routes draw on, arrows grow, areas ring around, labels fade up. Always drive them with `env4` / smoothstep windows.

## 5. API reference

**Camera and points**
- `loadMap(assetBase, name = "south_asia")`: loads vectors, base relief and every detail region listed in
  `<name>_details.json`. Await it in `setup`.
- `place(map, "Leh")`: looks up any of the 347 Natural Earth places (case-insensitive). It throws if the name is missing; then
  define the point yourself with a sourced comment.
- `fitView(map, points, W, H, padPx, safe?)`: a view that frames the points inside the safe area.
- `viewLerp(map, a, b, u)`: smooth push between views (geometric zoom, so it feels like a constant-speed dolly).
- `at(map, view, W, H, point)`: screen x/y of a lon/lat. Points can be `{lon, lat}` or `[lon, lat]`.
- `kmBetween(a, b)`: great-circle distance.

**Base map**
- `drawMap(ctx, map, view, style, rect?)`: sea, land, relief, lakes, rivers, coast. Minor rivers appear only when
  zoomed in. Detail terrain fades in automatically once you zoom past ~1 px/km, and its height colours past ~3 px/km.
- `MAP_STYLES.night`: dark navy, for modern stories (1990s onwards). Follow with `vignette(ctx, W, H, 0.45, 0.5)` and a light `grain`.
- `MAP_STYLES.archive`: aged paper atlas, for 1940s–1980s stories. Follow with `paperOverlay(ctx, W, H)`.
- Pick **one look per episode** and keep it for every map shot.

**Overlays** (draw after `drawMap`, in this order: areas → routes/arrows → places → tags → furniture → title → credit)

| helper | use | key options |
|---|---|---|
| `drawArea(ctx,map,view,W,H, centre, radiusKm, t, o)` | soft highlighted region with a dashed ring | `color`, `fill`, `squash`, `angle` |
| `drawRoute(ctx,map,view,W,H, from, to, t, o)` | flight / convoy / march line that draws on | `head: "plane" \| "arrow" \| "dot" \| "none"`, `bend` (curve; negative bends the other way), `dashed`, `width`, `headSize`, `glow: "none"` on archive |
| `drawAdvance(ctx,map,view,W,H, waypoints, t, o)` | broad tapered movement arrow (opposing side), labelled "approx." | `color: st.danger`, `width`, `endWidth`, `alpha` |
| `drawPlace(ctx, xy, label, t, o)` | labels | `kind: "major"` (city) · `"minor"` (town) · `"site"` (airfield, village, battle site: ringed dot) · `"water"` (italic river/lake, use `ink: st.water`, `angle` to follow the river) · `"region"` (wide-tracked caps, no dot). `side: right/left/above/below` to dodge collisions |
| `drawTag(ctx, xy, text, t)` | pill for a computed number ("≈ 650 KM BY AIR") | `ink`, `bg` (archive: `ink:"#f3ead6", bg:"rgba(43,33,22,0.88)"`) |
| `drawScaleBar(ctx, view, x, y, maxPx)` | auto "nice" km bar (1/2/5×10ⁿ) | close-ups only |
| `drawNorth(ctx, x, y, size, view.rotation)` | north arrow | close-ups only |
| `drawInset(ctx, map, rect, regionView, mainView, W, H, style, a)` | small locator card showing where the close-up is | `regionView = fitView(map, [[67,7],[92,36]], w, h, 6, {top:0,right:0,bottom:0,left:0})` |
| `drawMapTitle(ctx, kicker, title, a, style)` | date kicker + serif title, top-left | one per shot |
| `drawMapCredit(ctx, W, H, a, ink, text?)` | required credit and neutrality line | every map shot |

**Label collisions:** after placing labels, look at the still. If two labels or a label and an arrow touch, change
`side`, nudge the label point a little (labels can sit beside their dot), or drop the less important label.
Never let labels overlap the title block (top ~470 px) or the credit line.

## 6. Adding a new place or region

**A town that already exists in Natural Earth:** just `place(map, "Kargil")`. To see every name:
`node -e "console.log(require('./assets/generated/maps/south_asia.json').places.map(p=>p.name).join(', '))"`.

**A village, airfield, pass, post or battle site:** write it in the scene with its source:
```ts
const ZOJI_LA = { lon: 75.4717, lat: 34.2789 }; // Wikipedia "Zoji La" coordinates
```
Put the same source in the episode's `research.md` next to the claim that mentions the place.

**Sharp terrain for a new close-up area** (any area outside Kashmir looks soft beyond ~1 px/km without this):
```
python tools/build_terrain.py <name> <minLon> <minLat> <maxLon> <maxLat>
#   e.g. kargil:  python tools/build_terrain.py kargil 75.2 33.9 77.2 35.0
#   e.g. longewala (Thar): python tools/build_terrain.py thar 69.5 26.5 71.5 28.2
```
- Keep a region at most ~4° × 3°. It downloads ~80–130 elevation tiles (cached in `cache/terrain/`) and writes
  ~4 MB of PNGs to `assets/generated/maps/`, registering the region in `south_asia_details.json`.
  `loadMap` picks it up automatically.
- Make the box a bit bigger than the close-up view, so the feathered edge never shows during the push-in.
- Then credit the elevation source on close-up shots:
  `drawMapCredit(ctx, W, H, 0.7, st.ink, "MAP: NATURAL EARTH · SRTM · BOUNDARIES NOT SHOWN")`.

**A different part of the world** (e.g. a story in Europe or the Middle East):
1. Copy `src/tools/build-map.ts` settings: change `LON0/LAT0` (the projection centre: middle of the area) and `BBOX`,
   and write to a new name (e.g. `middle_east.json`). Change the same constants in `tools/build_relief.py` and
   `tools/build_terrain.py` (`LON0`, `LAT0`) and pass `--base middle_east` to `build_terrain.py`.
2. Run `npx tsx src/tools/build-map.ts`, `python tools/build_relief.py`, `python tools/build_terrain.py ...`.
3. `loadMap(env.assetBase, "middle_east")`.
All three builders must share the **same projection centre**, or layers will not line up.

**Rebuilding the South Asia data from scratch:** `npx tsx src/tools/build-map.ts && python tools/build_relief.py &&
python tools/build_terrain.py kashmir 72.9 32.4 76.7 35.4`. Downloads are size-capped and cached in `cache/`.

## 7. Look rules (what makes it feel premium, not "AI")

- **Real terrain carries the beauty.** Don't add fake glows, lens flares, neon grids, scan lines, radar sweeps or
  "hologram" effects. Shading + muted colour + crisp type is the whole look.
- **Two type voices only:** serif display for the title (`drawMapTitle`), condensed caps for places, mono for
  numbers and the credit. These helpers already do it.
- **One accent colour** per look (gold on night, oxblood on archive) for the route, highlight and site rings;
  `danger` red only for opposing movement.
- **Few labels:** at most ~6 labels on screen. Each must matter to the narration line playing at that moment.
- **Camera:** slow pushes (`viewLerp` over 1.5–2.5 s), with labels settling after the camera stops. No spinning,
  no shaking, no rotation unless the story needs a heading change.
- **Timing with narration:** the locator lands on the first mention of the region; the route draws while the
  narrator says the journey; the close-up arrives on the place name.

## 8. QC checklist for a map shot

- [ ] No border lines anywhere; the credit line is present (with SRTM on close-ups that use detail terrain).
- [ ] Every point comes from `place()` or a sourced coordinate; every distance comes from `kmBetween`.
- [ ] Arrows say "approx." and are broad, with no tactical detail.
- [ ] No label overlaps another label, the arrow, the title or the credit, checked in stills at the start, middle and end of each shot.
- [ ] Text inside the safe area (run `pnpm studio still <comp> <f> --scale 0.5` and look).
- [ ] No visible data edges: wide shots fit inside 52–102°E / 0–46°N, and close-ups sit inside a detail region.
- [ ] One look (night or archive) for the whole episode.
