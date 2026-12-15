# GSAP timelines

Sequencing multiple tweens. Read `core.md` first for tween vars/easing.

## Creating one

```javascript
const tl = gsap.timeline();
tl.to(".a", { x: 100, duration: 1 })
  .to(".b", { y: 50, duration: 0.5 })
  .to(".c", { opacity: 0, duration: 0.3 });
```

Tweens append one after another by default. Use the **position
parameter** (third argument, or a `position` in vars) to place them
elsewhere:

- **Absolute**: `1` — start at 1 second.
- **Relative** (default): `"+=0.5"` after the previous end, `"-=0.2"`
  before it.
- **Label**: `"labelName"`, or `"labelName+=0.3"`.
- **Placement shorthand**: `"<"` — start with the previously-added
  tween; `">"` — start when it ends (the default); `"<0.2"` — 0.2s
  after the previous tween's start.

```javascript
tl.to(".a", { x: 100 }, 0);
tl.to(".b", { y: 50 }, "+=0.5");
tl.to(".c", { opacity: 0 }, "<");
tl.to(".d", { scale: 2 }, "<0.2");
```

## Defaults and labels

```javascript
const tl = gsap.timeline({ defaults: { duration: 0.5, ease: "power2.out" } });
tl.to(".a", { x: 100 }).to(".b", { y: 50 }); // both inherit duration + ease

tl.addLabel("intro", 0);
tl.to(".a", { x: 100 }, "intro");
tl.addLabel("outro", "+=0.5");
tl.play("outro");
```

Prefer `defaults` over repeating the same `duration`/`ease` on every
child tween, and prefer labels over hardcoded absolute times once a
sequence has more than two or three beats — they stay readable when the
sequence is edited later.

## Nesting

```javascript
const master = gsap.timeline();
const child = gsap.timeline();
child.to(".a", { x: 100 }).to(".b", { y: 50 });
master.add(child, 0);
master.to(".c", { opacity: 0 }, "+=0.2");
```

## Playback control

```javascript
tl.play();
tl.pause();
tl.reverse();
tl.restart();
tl.time(2);       // seek to 2s
tl.progress(0.5); // seek to 50%
tl.kill();        // kill timeline + children
```

## Do not

- Chain animations with `delay` when a timeline + position parameter
  would sequence them more legibly.
- Skip `defaults` when several child tweens share duration/ease.
- Nest a ScrollTrigger inside a child tween of a timeline — put
  ScrollTrigger config on the timeline (or a top-level tween) only; see
  `scrolltrigger.md`.
