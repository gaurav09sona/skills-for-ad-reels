# Build on it: painters, scene types and the generator

## How a page is put together

`build.mjs` writes one `index.html`:

- one HyperFrames clip per scene (`<div class="clip sc" data-start data-duration>`), later scenes above earlier ones.
  A clip starts early when its transition needs a pre-roll and the one before it ends late enough to be covered;
- inside each clip, the scene camera (`snippets/scene.html`): a camera wrapper holding the background and the body
  (the scene type's painters), and a cover layer above it for iris, truchet and dive transitions;
- a caption clip (narrated films) and a HUD clip (optional) on top, then the audio elements;
- one script: `painter.js`, `mblur.js`, the JS of every snippet used (once each), then one paused GSAP timeline and
  a list of painter calls.

## The painter contract

A painter is a pure function of time. The timeline's `onUpdate` calls every registered painter with its local time
on every seek, in any order (a render worker jumps around; a snapshot seeks straight to a frame). So:

- Never `Math.random`, `Date.now` or `performance.now`: use `U.rng(seed)` (at build time), `U.hash`, `U.nz` (noise).
- Recompute everything from the local time inside the painter; build DOM once, outside it.
- Read layout (`offsetWidth`) inside the painter, every frame: a web font can land after the build function runs.
- One element, one driver: an element is moved by a painter or by a GSAP tween, never both.
- Never set `visibility: "visible"` on your own nodes: use `""` or `"inherit"`. An explicit visible shows through a
  clip the runtime has hidden.
- `U.win(a, b)` before registering: the painter runs whenever the film time is inside [a, b], with its local time
  clamped to [0, D]. build.mjs wraps every scene's painters in its clip window.
- `U.shared` lets a painter publish measured layout (the headline publishes its box; the strike reads it).
- A painter that throws is logged once and skipped (`hyperframes check` shows console errors).

## The snippet format

Every technique is one file in `snippets/` with three marked blocks:

```html
<style>/* @@CSS START */ .ms-xx-thing { ... } /* @@CSS END */</style>
<!-- @@HTML START --> <div id="__P__" class="ms-host ms-xx"> ... </div> <!-- @@HTML END -->
<script>// @@JS START
function ms_name(tl, T, D, U, P, o) { o = Object.assign({ ...defaults }, o || {}); /* build DOM */ U.paint(T, D, function (lt) { /* pose */ }); }
// @@JS END</script>
```

`__P__` is replaced by a unique prefix per instance (every id inside is `__P__-something`). The CSS and JS go on the
page once; the HTML once per instance. The header comment of each file lists its params and the numbers that work.

The library: `scene`, `headline`, `stat`, `cta`, `cursor`, `screen` (written for this generator) and `beat-cuts`,
`bounce-stack`, `caption-band`, `colour-world`, `device-push`, `ease-dots`, `highlight-burst`, `hit-burst`, `hud`,
`iris`, `letter-drop`, `outline-field`, `pain-beat`, `point-cloud`, `push`, `radial-orbit`, `rail-dot`, `scramble`,
`screen-card`, `shape-morph`, `slam`, `starburst-lockup`, `step-title`, `tap-ripple`, `truchet`, `versus-card`, `vwhip`,
`whip`, `width-wave`, `zoom-through`. Several are not used by a scene type yet (`pain-beat`, `point-cloud`, `slam`,
`bounce-stack`, `vwhip`, `device-push`, `push`, `rail-dot`, `screen-card`): they are ready to wire into your own scene types.

## Add a scene type

In `build.mjs`, add a builder to `BUILD` and its name to `TYPES` (and a default length to `defaultBeats`):

```js
BUILD.quote = function (ctx) {
  const s = ctx.sc, th = ctx.th;                       // the scene's fields and its theme tokens
  ctx.body.push(ctx.fx("scramble", ctx.P + "q", {      // a painter instance: html into the scene body
    items: [{ text: s.text.toUpperCase(), t: ctx.enter + 0.05, mode: "decode", align: "center", y: 900, size: 64,
      font: "disp", weight: 800, color: th.fg }] }));
  ctx.sfx("tick", 0.05, 0.3);                          // a sound at a local time, with a volume
  ctx.hit(0.05, "quote");                              // a rhythm hit (the tempo report checks the gaps)
};
```

`ctx` gives you: `sc` (the scene), `th` (tokens: bg fg fg2 acc acct onacc alarm alarmt), `T0` (its downbeat), `L`
(its length in seconds), `enter` (when it becomes readable after a cover), `P` (its id prefix), `fx(name, prefix,
params, lead)` (a painter whose local 0 is `lead` seconds before the downbeat), `gate(html, a, b)` (show a host only
in [a, b)), `sfx`, `hit`, and the globals `W`, `H`, `F9` (portrait), `SAFE` (the safe area), `BEAT`, `HB` (half a
beat), `LOOK`, `BRAND`. Lay out for both formats (check `F9`), keep text inside `SAFE`, make sure something moves on
the downbeat, and read snapshots of it in both formats.

## Add a painter

Copy a small snippet (`tap-ripple.html` is a good start), rename its function `ms_<name>` and its classes
`ms-<short>-`, keep the three markers, and follow the contract above. Wire it into a builder with `ctx.fx("<name>",
...)`. Test it alone first: a one-scene brief, `node build.mjs`, `npm run lint`, `npm run check`, then snapshots
every 0.05 to 0.1s across its motion.

## Change a look, a transition or a timing

- A look: `LOOKS` in build.mjs (looks.md, "Adding a look").
- The transition set: the look's `tx`; one cut: `"in"` on the scene.
- Transition timings: `PRE` and `POST` (pre-roll and post-roll per kind) and the cover block in the main loop.
- Entry physics and exits: `snippets/headline.html` (`enter()` and `leave()`).
- Keep every change deterministic, rebuild, lint, check, and read the cut strips from `qa_scan.sh`.
