/* edit-templates/edit.js: E.scene(tl, el, spec) builds one long-form insert (EDIT.md step 5). Kinds:
     chapter {n, title, sub}         full card: chapter number + title (a chapter turn; 3-4 s)
     point   {eyebrow, text}         one statement, [marker] on 1-2 words (side; 5-7 s)
     list    {title, items: [..3]}   up to 3 short points, revealed one by one (side; 6-9 s)
     stat    {value, prefix, suffix, decimals, label, source}  one number that counts up (side; 5-7 s)
     quote   {text, by}              a line worth repeating (side; 6-8 s)
     lower   {name, role}            name + role on top of the speaker, transparent (over; 4-5 s)
     end     {title, sub}            last card: the next video / the one action (full; 4-6 s)
   Common: start, dur (s). Text in [brackets] gets the marker. A text that leaves the safe area or is set below 54 px
   (at 1080 px on the short side; 34 px once side mode shrinks the card to 64%) paints a red bar with the reason on every frame: shorten the words, never shrink. */
(function () {
  const LIMIT = { chapter: 6, point: 14, list: 5, quote: 22, end: 10, lower: 6 };   // max words per text field
  const ITEM = 5, BY = 6;   // max words per list item / quote author
  const esc = v => String(v ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const fmt = s => (+s.value || 0).toFixed(s.decimals ?? 0);
  const mk = s => String(s ?? "").replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c])).replace(/\[([^\]]+)\]/g, '<span class="mk">$1</span>');
  const words = s => String(s ?? "").replace(/[\[\]]/g, "").split(/\s+/).filter(Boolean).length;
  const h = (tag, cls, html, style) => `<${tag} class="${cls}"${style ? ` style="${style}"` : ""}>${html}</${tag}>`;
  const size = (base, n, min) => `font-size:calc(${Math.max(min, Math.round(base - Math.max(0, n - 4) * (base - min) / 10))} * var(--u))`;

  function build(s) {
    switch (s.kind) {
      case "chapter": return { solid: true, html: `<div class="safe">${h("div", "eyebrow e-in", `Chapter ${esc(s.n)}`)}${h("h1", "head e-in", mk(s.title), size(150, words(s.title), 100))}${s.sub ? h("p", "body e-in", mk(s.sub)) : ""}</div>` };
      case "point": return { solid: true, html: `<div class="safe"><div class="card e-in">${s.eyebrow ? h("div", "eyebrow", mk(s.eyebrow)) : ""}${h("h2", "head", mk(s.text), size(124, words(s.text), 84))}</div></div>` };
      case "list": return { solid: true, html: `<div class="safe">${h("h2", "head e-in", mk(s.title), "font-size:calc(96 * var(--u))")}${(s.items || []).slice(0, 3).map((t, i) => `<div class="card row e-in">${h("div", "dot", i + 1)}${h("div", "item", mk(t))}</div>`).join("")}</div>` };
      case "stat": return { solid: true, html: `<div class="safe"><div class="card e-in" style="text-align:center">${h("div", "num", `${esc(s.prefix)}<span class="e-count">0</span>${esc(s.suffix)}`)}${h("p", "body", mk(s.label), "font-size:calc(68 * var(--u));color:var(--text)")}${s.source ? h("p", "body", mk(s.source), "font-size:calc(56 * var(--u))") : ""}</div></div>` };
      case "quote": return { solid: true, html: `<div class="safe"><div class="card e-in">${h("div", "qmark", "&ldquo;")}${h("div", "quote", mk(s.text), size(96, words(s.text), 70))}${s.by ? h("p", "body", `&mdash; ${mk(s.by)}`, "margin-top:calc(24 * var(--u))") : ""}</div></div>` };
      case "lower": return { solid: false, html: `<div class="lower">${h("div", "name e-in", mk(s.name))}${s.role ? h("div", "role e-in", mk(s.role)) : ""}</div>` };
      case "end": return { solid: true, html: `<div class="safe" style="align-items:center;text-align:center">${h("h1", "head e-in", mk(s.title), size(140, words(s.title), 96))}${s.sub ? h("p", "body e-in", mk(s.sub)) : ""}</div>` };
    }
    throw new Error(`edit.js: unknown kind ${s.kind}`);
  }

  function check(el, s) {
    const bad = [];
    for (const k of ["title", "text", "name", "label"]) if (s[k] && LIMIT[s.kind] && words(s[k]) > LIMIT[s.kind]) bad.push(`${k} has ${words(s[k])} words, max ${LIMIT[s.kind]}`);
    (s.kind === "list" ? s.items || [] : []).forEach((t, i) => { if (words(t) > ITEM) bad.push(`item ${i + 1} has ${words(t)} words, max ${ITEM}`); });
    if (s.by && words(s.by) > BY) bad.push(`by has ${words(s.by)} words, max ${BY}`);
    const c = el.querySelector(".e-count"), was = c && c.textContent;
    if (c) c.textContent = fmt(s);   // measure the number the counter ends on, not its 0
    const st = el.closest("#stage").getBoundingClientRect(), u = Math.min(st.width, st.height) / 1080, m = Math.min(st.width, st.height) * 0.05;
    el.querySelectorAll(".head,.body,.item,.eyebrow,.num,.quote,.name,.role").forEach(t => {
      const r = t.getBoundingClientRect(), fs = parseFloat(getComputedStyle(t).fontSize);
      if (r.left < st.left + m - 1 || r.top < st.top + m - 1 || r.right > st.right - m + 1 || r.bottom > st.bottom - m + 1) bad.push(`"${t.textContent.slice(0, 30)}" leaves the safe area`);
      if (fs < 54 * u - 0.5) bad.push(`"${t.textContent.slice(0, 30)}" is ${Math.round(fs / u)} px, under 54 (34 after the side layout shrinks it to 64%)`);
      if (t.scrollWidth > t.clientWidth + 1) bad.push(`"${t.textContent.slice(0, 30)}" overflows its box`);
    });
    if (c) c.textContent = was;
    if (bad.length) { el.insertAdjacentHTML("beforeend", `<div class="e-bad">FIX: ${bad.join("; ")}</div>`); console.error("edit.js:", bad.join("; ")); }
  }

  function scene(tl, el, s) {
    const b = build(s), start = s.start ?? 0, dur = s.dur ?? 5;
    el.classList.add("e-scene"); if (b.solid) el.classList.add("solid");
    el.innerHTML = b.html;
    document.fonts.ready.then(() => check(el, s));   // measure with the real font, not the fallback
    const ins = el.querySelectorAll(".e-in"), out = Math.max(start + 0.6, start + dur - 0.35);
    // enter: rise + fade, staggered so one new thing appears at a time; list items 0.5 s apart
    tl.fromTo(ins, { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out", stagger: s.kind === "list" ? 0.5 : 0.12 }, start + 0.05);
    const c = el.querySelector(".e-count");
    if (c) { const o = { v: 0 }; tl.to(o, { v: +s.value || 0, duration: Math.min(1.6, dur * 0.35), ease: "power2.out", onUpdate: () => { c.textContent = o.v.toFixed(s.decimals ?? 0); } }, start + 0.2); }
    if (b.solid) tl.fromTo(el.querySelector(".safe"), { scale: 1 }, { scale: 1.025, duration: dur, ease: "none" }, start);   // slow push: the frame never sits dead
    tl.to(ins, { opacity: 0, y: -20, duration: 0.3, ease: "power2.in" }, out);
  }
  window.E = { scene, words };
})();
