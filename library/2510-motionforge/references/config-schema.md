# Config schema — `project.config.json`

The config is the single source of truth for a MotionForge project. It holds the
style brief, the scene rundown, and the asset manifest. The HTML deliverable is
generated from it, and future edits (swap an image, reorder scenes, change a
duration) happen in the config, not in timeline code.

Copy `assets/project.config.json` and fill it. Everything else in the skill
refers to the field names below.

## Top level

```jsonc
{
  "meta":   { ... },   // format facts: title, ratio, duration, fps, audio, type
  "brief":  { ... },   // the style brief (Law #3): how it looks and moves
  "assets": [ ... ],   // the asset manifest: every swappable image/clip/audio
  "scenes": [ ... ]    // the rundown: ordered scenes, each reading from assets
}
```

## `meta`

```jsonc
"meta": {
  "title":    "Acme Launch Opener",
  "type":     "opener",          // opener | bumper | intro | typography | explainer | title
  "ratio":    "16:9",            // 16:9 | 9:16 | 1:1  -> sets stage W/H
  "duration": 30,                // seconds; the timeline total
  "fps":      60,                // render fps for export
  "audio":    "none"             // none | vo | music
}
```

`ratio` drives the stage constants: `16:9` = 1920×1080, `9:16` = 1080×1920,
`1:1` = 1080×1080. Every recipe still works; only the stage constants change.

## `brief` — the style brief (Law #3)

One block, decided before any code, shown to the user with the rundown.

```jsonc
"brief": {
  "theme":       "developer tooling that feels fast and precise",
  "adjectives":  ["sharp", "confident", "technical"],
  "concept":     "one-feature-demo",     // a concept id from styles.md "Concept menu"
  "structureFingerprint": "concept · 5 scenes · main object per scene · opener · closer",
  "palette": {
    "primary": "#2F77FF", "base": "#0B0E14", "accent": "#7CF0C6",
    "source":  "primary + accent from brand logo; base is a derived deep ink"
  },
  "fonts":  { "display": "Clash Display", "support": "Inter" },
  "backgroundSurface": "duotone-diagonal",   // menu §7d in techniques.md
  "backgroundMotion":  "grid-breathing",     // menu §7c in techniques.md
  "objectStyle":       "glossy-3d",          // menu §7e in techniques.md
  "emphasis":          "box",                // none | pill | under | marker | box | color | strike
  "transitions":       ["push-through", "card-rotate-in"],   // menu §4c, >=2, >=1 with depth
  "signatureMotion":   "cursor-driven UI reacting to clicks",
  "specialMoment":     "3D dive through the app icon at the midpoint"
}
```

Every value maps to a menu in `references/techniques.md` or
`references/styles.md`. Colors carry a `source`; a color not from the brand is
written as "derived: reason".

## `assets` — the asset manifest

Every swappable thing (image cutout, video clip, audio) is one entry. This is
what the GPT image pipeline fills and what a future editor re-points.

```jsonc
"assets": [
  {
    "id":          "hero-robot",        // referenced by scenes[].assets
    "type":        "image",             // image | clip | audio
    "file":        "assets/hero-robot.png",
    "transparent": true,                // images default true (cutout PNG)
    "source":      "gpt",               // gpt | user | stock | generated
    "prompt":      "flat-illustration friendly robot ...",  // the GPT image prompt (see asset-generation.md)
    "notes":       "faces slightly left; used as the recurring subject"
  },
  {
    "id":   "vo",
    "type": "audio",
    "file": "assets/vo.mp3",
    "source": "user"
  }
]
```

Rules:
- `id` is stable; scenes bind by `id`, never by filename, so a file swap does
  not touch scenes.
- `image` assets are transparent PNG cutouts by default (see
  `asset-generation.md`); `transparent: false` only for full-bleed backdrops.
- `prompt` is stored so the exact GPT prompt is reproducible and editable.

## `scenes` — the rundown

Ordered array. Each scene declares its style, timing, text (max two tiers),
which assets it uses, and its camera/background/transition presets.

```jsonc
"scenes": [
  {
    "id":        "s1",
    "start":     0,                 // seconds on the master timeline
    "dur":       4,
    "style":     "sinematik-gelap", // a style direction from styles.md
    "text":      { "line": "Ship faster", "tier2": "" },   // tier2 optional; never a third tier
    "textDoor":  "inUp",            // inUp|inDown|inLeft|inRight|inDepth|inMask|inWords
    "assets":    ["hero-robot"],
    "camera":    "into",            // into | settle | look | home | breath  (motion-engine.md)
    "bgMotion":  "grid-breathing",  // may override brief.backgroundMotion per scene
    "transitionOut": "push-through" // from brief.transitions
  }
]
```

Constraints the renderer and the anti-PPT guards enforce:
- `text.line` + optional `text.tier2` only — a third text field is rejected.
- Two consecutive scenes must differ in `textDoor` and in visual size/position.
- Every scene has a `bgMotion` (no static background).
- Scenes with the same `style` still change because `camera` moves, not because
  a section fades.

## How the config reaches the deliverable

The shipped `index.html` must open under `file://`, where `fetch('...json')`
fails. So at build time the config is **inlined**:

```html
<script>
window.CONFIG = { /* the full contents of project.config.json, pasted here */ };
</script>
```

Keep `project.config.json` as the editable source of truth in the project
folder. Inline a copy into `index.html`. When a value changes, update both (or
regenerate the inline block from the JSON). The renderer in
`assets/starter-opener.html` reads only `window.CONFIG`.

## Minimal valid config

```json
{
  "meta": { "title": "Untitled", "type": "opener", "ratio": "16:9", "duration": 8, "fps": 60, "audio": "none" },
  "brief": { "theme": "", "adjectives": ["","",""], "concept": "", "palette": { "primary": "#8A8F98", "base": "#111318", "accent": "#C4C8CF", "source": "placeholder" }, "fonts": { "display": "", "support": "" }, "backgroundSurface": "", "backgroundMotion": "", "objectStyle": "", "emphasis": "none", "transitions": [], "signatureMotion": "", "specialMoment": "" },
  "assets": [],
  "scenes": []
}
```

Placeholder gray palette means the style has not been derived yet — the same
signal as the gray starter.
