/* Motion kit moves: small reusable animations. Each returns a gsap.timeline,
 * so you place it on the main timeline with tl.add(move, position).
 *
 *   tl.add(M.title(".title"), "intro")
 *   tl.add(M.counter(".kw", { to: 3, decimals: 1, suffix: " kW" }), "intro+=0.5")
 *
 * Everything is driven by the timeline (no CSS animations, no rAF), so it seeks
 * and renders frame-perfectly.
 */
(function () {
  const S = Motion.style;
  const $ = (x) => gsap.utils.toArray(x);

  // Typographic minus and fixed decimals.
  const num = (v, decimals = 0) =>
    v.toLocaleString("en-US", { minimumFractionDigits: decimals, maximumFractionDigits: decimals }).replace("-", "−");

  const moves = {
    /* Text reveal from a mask. by: "chars" | "words" | "lines". */
    title(el, { by = "chars", stagger, dur = S.dur.m, ease = "power4.out" } = {}) {
      const split = SplitText.create(el, {
        type: by === "lines" ? "lines" : "words,chars",
        mask: by === "lines" ? "lines" : "words",
      });
      const st = stagger ?? { chars: 0.022, words: 0.07, lines: 0.12 }[by];
      return gsap.timeline().from(split[by], { yPercent: 110, duration: dur, stagger: st, ease });
    },

    /* Fade and rise. Good default for anything that isn't a headline. */
    fadeUp(els, { y = 28, dur = S.dur.m, stagger = S.stagger } = {}) {
      return gsap.timeline().from($(els), { y, autoAlpha: 0, duration: dur, stagger });
    },

    fadeOut(els, { y = -16, dur = S.dur.s, stagger = 0 } = {}) {
      return gsap.timeline().to($(els), { y, autoAlpha: 0, duration: dur, stagger, ease: S.easeIn });
    },

    /* Scale in with a little overshoot: icons, dots, arrowheads, badges. */
    pop(els, { dur = S.dur.s, stagger = S.stagger, from = 0.4 } = {}) {
      return gsap.timeline().from($(els), {
        scale: from, autoAlpha: 0, duration: dur, stagger, ease: "back.out(2.2)", transformOrigin: "50% 50%",
      });
    },

    /* Tween a number in el's text. format(v) overrides prefix/decimals/suffix. */
    counter(el, { from = 0, to, dur = S.dur.l, decimals = 0, prefix = "", suffix = "", format, ease = "power2.out" } = {}) {
      const node = $(el)[0];
      const fmt = format || ((v) => prefix + num(v, decimals) + suffix);
      const o = { v: from };
      node.textContent = fmt(from);
      return gsap.timeline().to(o, { v: to, duration: dur, ease, onUpdate: () => (node.textContent = fmt(o.v)) });
    },

    /* Draw stroked SVG paths/lines on. reverse draws from the far end. */
    draw(els, { dur = S.dur.l, stagger = 0.1, ease = S.easeInOut, reverse = false } = {}) {
      return gsap.timeline().fromTo(
        $(els),
        { drawSVG: reverse ? "100% 100%" : "0%" },
        { drawSVG: "0% 100%", duration: dur, stagger, ease }
      );
    },

    /* Callout group: draws .mo-line, pops .mo-head, fades in .mo-label. */
    callout(group, { dur = S.dur.m } = {}) {
      const g = $(group)[0];
      const t = gsap.timeline();
      const line = g.querySelectorAll(".mo-line");
      const head = g.querySelectorAll(".mo-head");
      const label = g.querySelectorAll(".mo-label");
      if (line.length) t.add(moves.draw(line, { dur, ease: S.ease }));
      if (head.length) t.add(moves.pop(head, { dur: S.dur.xs }), "-=0.1");
      if (label.length) t.add(moves.fadeUp(label, { y: 12, dur: S.dur.s }), "-=0.15");
      return t;
    },

    /* Bars grow from their baseline. axis "y" grows up, "x" grows right.
     * size: true tweens width/height instead of scale, so content after the
     * bar (like a value label) gets pushed along. */
    bars(els, { axis = "y", dur = S.dur.l, stagger = 0.12, ease = "power3.out", size = false } = {}) {
      const t = gsap.timeline();
      if (size) {
        const prop = axis === "y" ? "height" : "width";
        return t.from($(els), { [prop]: 0, duration: dur, stagger, ease });
      }
      const k = axis === "y" ? "scaleY" : "scaleX";
      return t.from($(els), {
        [k]: 0, duration: dur, stagger, ease, transformOrigin: axis === "y" ? "50% 100%" : "0% 50%",
      });
    },

    /* Move el along an SVG path. start/end are 0..1 fractions of the path. */
    follow(el, path, { dur = S.dur.xl, start = 0, end = 1, rotate = false, ease = S.easeInOut } = {}) {
      return gsap.timeline().to($(el), {
        duration: dur, ease,
        motionPath: { path, align: path, alignOrigin: [0.5, 0.5], autoRotate: rotate, start, end },
      });
    },

    /* Morph one SVG shape into another (selector or path data). */
    morph(el, to, { dur = S.dur.l, ease = S.easeInOut } = {}) {
      return gsap.timeline().to($(el), { morphSVG: to, duration: dur, ease });
    },

    /* Quick attention pulse. */
    pulse(els, { scale = 1.12, dur = S.dur.s } = {}) {
      return gsap.timeline().to($(els), {
        scale, duration: dur / 2, yoyo: true, repeat: 1, ease: "power1.inOut", transformOrigin: "50% 50%",
      });
    },

    /* Wipe a block in from one side with a clip-path reveal. */
    wipe(els, { from = "left", dur = S.dur.m, stagger = S.stagger } = {}) {
      const start = { left: "inset(0 100% 0 0)", right: "inset(0 0 0 100%)", top: "inset(0 0 100% 0)", bottom: "inset(100% 0 0 0)" }[from];
      return gsap.timeline().fromTo($(els), { clipPath: start }, { clipPath: "inset(0 0% 0 0)", duration: dur, stagger, ease: S.easeInOut });
    },

    /* Scene change: fade the old scene out and the new one in. */
    swap(from, to, { dur = S.dur.m } = {}) {
      return gsap.timeline()
        .to($(from), { autoAlpha: 0, duration: dur * 0.6, ease: S.easeIn })
        .fromTo($(to), { autoAlpha: 0 }, { autoAlpha: 1, duration: dur * 0.6, ease: S.ease }, `-=${dur * 0.2}`);
    },

    /* Continuous spin over a span of the timeline (fans, gears, loaders). */
    spin(els, { turns = 1, dur = S.dur.xl } = {}) {
      return gsap.timeline().to($(els), { rotation: `+=${360 * turns}`, duration: dur, ease: "none", transformOrigin: "50% 50%" });
    },
  };

  Motion.moves = moves;
  window.M = moves; // shorthand for scene files
  Motion.num = num;
})();
