# Snappy loop — the bouncy, dense, fast style (and how to make it loop)

This is the style behind `samples/promo-loop`: everything lands with a bounce
and a click, beats are 0.1–0.3 s apart, colour fields carry the act breaks, and
the close EXITS so the last frame equals the first — a seamless GIF-style loop.
Use it for product loops, feature teasers, launch bumpers, social promos.

It is a **style**, not a skeleton: the acts, objects and colours still come from
the product and the config. What is fixed is the motion language below.

## The feel, in one paragraph

Bright ground, soft blobs, a little grain. Each act is a real scene: a card, a
device, a terminal, a phone, cutout assets. Nothing fades in — things SLAM in
(`back.out`) and settle with a 60 ms click. Actions get a tap ripple. Camera
cuts or short pushes (0.5–0.9 s) follow the action. Act breaks are full-frame
colour fields that slide or burst, never cross-fades. Headlines are two big
lines per act, in and out with doors. Total 12–18 s. The end tears everything
down and returns the camera to the t=0 framing so it loops.

## The helpers (copy these)

```js
const IR={immediateRender:false};
/* lock-in signature: slam + click. Use on EVERYTHING that arrives. */
const lockIn=(el,at,{from={y:60,scale:.8},to={},dur=.6,click=true}={})=>{
  tl.fromTo(el,{autoAlpha:0,...from},{autoAlpha:1,x:0,y:0,scale:1,rotate:0,...to,duration:dur,ease:'back.out(1.6)',...IR},at);
  if(click){tl.to(el,{scale:.965,duration:.06,ease:'power1.in'},at+dur);tl.to(el,{scale:1,duration:.12,ease:'power2.out'},at+dur+.06);}};
const click=(el,at)=>{tl.to(el,{scale:.965,duration:.06,ease:'power1.in'},at);tl.to(el,{scale:1,duration:.12,ease:'power2.out'},at+.06);};
/* tap ripple + button press */
const tap=(ring,btn,at)=>{tl.fromTo(ring,{autoAlpha:1,scale:.3},{scale:1.5,autoAlpha:0,duration:.5,ease:'power2.out',...IR},at);
  if(btn){tl.to(btn,{scale:.93,duration:.08,ease:'power1.in'},at);tl.to(btn,{scale:1,duration:.22,ease:'back.out(3)'},at+.08);}};
/* camera: short pushes and hard cuts */
const shot=(at,dur,s,fx,fy,ease='power2.inOut')=>tl.to(CAM,{s,fx,fy,duration:dur,ease},at);
const cutTo=(at,s,fx,fy)=>tl.set(CAM,{s,fx,fy},at);
```

Ring markup: `<div class="tap hid"></div>` with
`.tap{position:absolute;width:130px;height:130px;border-radius:50%;border:8px solid rgba(255,255,255,.95);box-shadow:0 0 0 6px rgba(76,141,255,.55);transform:scale(.3)}`.

## Rhythm rules

- **Density.** Inside an act, things land 0.1–0.3 s apart (a card row: `4.15,
  4.4, 4.65`). Never one thing per second.
- **Asymmetric.** In: 0.4–0.8 s `back.out`. Out: 0.25–0.4 s `power2.in` /
  `back.in`. Symmetric feels mechanical.
- **Every arrival clicks.** The 60 ms scale dip is what reads as weight.
- **Camera moves with the action, briefly.** A 0.5–0.9 s push into what just
  landed, then back to wide. Hard `cutTo` at an act start is fine.
- **Headlines are big and short.** Two lines, 96–104 px on a 1080-wide stage,
  one per act, doors: `inWords`, `inUp`, `inMask`, `inRight`; out with
  `outUp`/`outLeft`/`outDepth`. Centre them if the act has a camera push, or the
  push will clip a left-anchored line.
- **No flashes, no blinking.** No white flash frames, no sparkle props, no
  blinking carets. Energy comes from landings and fields, not strobing.

## Act breaks: colour fields, not fades

Full-frame panels above the previous act and below the next one:

| Move | Code | Feel |
|---|---|---|
| Band slides up | `tl.to('#fNavy .band',{yPercent:0,duration:.42,ease:'power3.inOut'},t)` (a soft band 0.15 s before the solid one) | new chapter |
| Circle bursts out of an object | `tl.to('#fBurst',{scale:17,duration:.5,ease:'power3.in'},t)` from a 200 px circle at the object | "it came from there" |
| Field slides in from the side | `tl.to('#fSlide',{xPercent:0,duration:.42,ease:'power3.inOut'},t)` | second colour beat |
| Panel/terminal slides up from the bottom | `tl.to('#term',{y:0,duration:.75,ease:'power3.out'},t)` then `click` | UI arrives |

The field is the background of the next act; hide the previous act's elements
while the frame is covered (`tl.set(...,{autoAlpha:0}, t+cover)`).

## Assets in the world

- Cutouts pop OUT of a device and hover above it with a drop shadow. Do not
  place them inside a busy screen image — they collide.
- Logos over a colour field get an app-style white edge (no box):
  `filter:drop-shadow(7px 0 0 #fff) drop-shadow(-7px 0 0 #fff) drop-shadow(0 7px 0 #fff) drop-shadow(0 -7px 0 #fff) drop-shadow(0 26px 30px rgba(0,0,0,.3))`.
- A logo can travel: dive into the phone (`x,y,scale:.2,autoAlpha:0`), then a
  second copy grows back out from the same point. Continuity sells it.

## Making it loop (the part people miss)

1. **Reset block at t=0.** The first thing on the timeline is a set of
   `tl.set(...)` calls that put EVERY element in its start state (hidden,
   `yPercent:100` fields, `scale:0` bursts, caret off, camera start framing).
   This is what `play(0)` re-applies each loop.
2. **The close exits.** Wordmark, pill, logo leave (0.35–0.45 s `power2.in`);
   the close field slides away (`yPercent:-100`, 0.5 s).
3. **The camera returns.** The last `shot()` pushes to exactly the framing the
   reset block sets at t=0 (e.g. `s:1.5, fx:400, fy:1250`). Last frame = first
   frame.
4. **Duration follows content.** ~15 s. `onComplete → play(0)`.
5. **Visibility changes live inside tweens** (`autoAlpha` in `fromTo`/`to`),
   not in bare `set()` calls mid-timeline, so scrubbing backward stays clean.

## Ground and texture

Cream/off-white ground with 2–3 large soft radial blobs (brand tints, 25–35 %
alpha) drifting on sines, plus a multiply grain tile at ~8 % that jitters at
12 fps from `t`. Dark grounds are fine for a night mood, but the bright ground
is what makes the bounce read as playful rather than heavy.

## Checklist

- [ ] Every arrival uses `lockIn` (bounce + click); actions get `tap`
- [ ] Beats 0.1–0.3 s apart inside an act; outs 0.25–0.4 s
- [ ] Act breaks are fields (band / burst / slide), no cross-fades
- [ ] Headlines centred where the camera pushes
- [ ] No flash frames, no sparkles, no blinking caret
- [ ] Cutouts hover above devices, not inside busy screens; logos on fields get
      the white edge
- [ ] Reset block at t=0; close exits; final camera = t=0 camera; loops
- [ ] 12–18 s total; verified with `snap.mjs` at act starts and the loop point
