/* Title and end cards in the Volta look (artifactbin design system): warm paper, a
 * Bricolage Grotesque headline with one acid-highlighted phrase (<mark>) and one
 * vermilion phrase (<em>), a hard-edged sticker that pops in, and a mono footer
 * with the episode tag and credits. Needs the Google Fonts link from the template.
 *
 *   Motion.titleCard("title", { head: `Heat pumps take<br><mark>1 J of electricity</mark><br>and give you <em>3 J of heat.</em>`,
 *     sticker: "WTF!?", ep: "EP 1", series: "How does that work?", credit: "@you & @claude" });
 *   Motion.endCard("end", { topic: "heat pumps", sticker: "Science!", ...same footer });
 *
 * Every episode ends on the same line: "And that's how <topic> work." (`verb: "works"` for a
 * singular topic). Pass `head` instead only to break the convention.
 *
 * Title: a freeze frame (head shown at once, sticker pops at 0.55 s), 2.8 s by default.
 * End: head rises in at 0.3 s, sticker pops at 1.2 s, 4.5 s by default, music fades over it.
 * Both are silent scenes marked `card: true`, so the series badge hides on them.
 */
(function () {
  const CSS = (n) => `
    .s-${n} { background: #f3eee4; color: #14110f; }
    .s-${n} .stack { position: absolute; left: 140px; top: var(--card-top, 110px); }
    .s-${n} .head { font: 800 132px/0.97 "Bricolage Grotesque", var(--font); letter-spacing: -0.035em; }
    .s-${n} .head mark { background: #d6f43a; color: #14110f; padding: 0 14px; margin: 0 -4px; box-decoration-break: clone; -webkit-box-decoration-break: clone; }
    .s-${n} .head em { font-style: normal; color: #ff4d1a; }
    .s-${n} .sticker { display: inline-block; margin-top: 46px; padding: 14px 40px 22px; transform-origin: 20% 50%; background: #ff4d1a; color: #14110f;
      border: 3px solid #14110f; box-shadow: 12px 12px 0 #14110f; font: 800 140px/1 "Bricolage Grotesque", var(--font); letter-spacing: -0.04em; }
    .s-${n} .foot { position: absolute; left: 140px; right: 140px; bottom: 90px; display: flex; justify-content: space-between; align-items: center;
      padding-top: 26px; border-top: 2px solid #14110f; font: 700 26px/1 "JetBrains Mono", ui-monospace, monospace; letter-spacing: 0.06em; text-transform: uppercase; }
    .s-${n} .ep { display: inline-flex; gap: 18px; align-items: center; }
    .s-${n} .ep b { background: #14110f; color: #f3eee4; padding: 8px 14px; }
  `;
  const HTML = (o) => `<div class="stack"><div class="head">${o.head}</div>${o.sticker ? `<div class="sticker">${o.sticker}</div>` : ""}</div>
    <div class="foot"><span class="ep">${o.ep ? `<b>${o.ep}</b>` : ""}${o.series || ""}</span><span>${o.credit || ""}</span></div>`;

  function card(name, o, kind) {
    if (kind === "end" && !o.head) o = { ...o, head: `And that's how<br><em>${o.topic || "it"}</em> ${o.verb || "work"}.` };
    const dur = o.duration ?? (kind === "end" ? 4.5 : 2.8);
    const popAt = o.popAt ?? (kind === "end" ? 1.2 : 0.55);
    Motion.scene(name, {
      card: true, duration: dur, hold: 0, css: CSS(name) + (o.css || ""), html: HTML(o),
      build(tl, { q, sfx }) {
        if (kind === "end") {
          tl.set(q(`.s-${name} .head`), { opacity: 0 }, 0);
          tl.fromTo(q(`.s-${name} .head`), { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.6, ease: "power3.out", immediateRender: false }, 0.3);
        }
        if (o.sticker) {
          tl.set(q(`.s-${name} .sticker`), { opacity: 0 }, 0);
          tl.fromTo(q(`.s-${name} .sticker`), { opacity: 0, scale: 0.5, rotation: -14 }, { opacity: 1, scale: 1, rotation: -5, duration: 0.4, ease: "back.out(2)", immediateRender: false }, popAt);
          if (o.sound !== false) sfx(o.sound || "pop", popAt, { vol: 0.6 });
        }
        tl.to({}, { duration: dur }, 0);
      },
    });
  }
  Motion.titleCard = (name, o) => card(name, o, "title");
  Motion.endCard = (name, o) => card(name, o, "end");
})();
