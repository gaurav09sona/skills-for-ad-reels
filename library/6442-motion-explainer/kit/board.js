/* Player tabs: Story (story.md) · Storyboard (storyboard.md) · Motion.
 * Loaded by motion.js when out/storyboard.js exists (kit/mo sync writes it).
 *
 * Storyboard: one section per scene. Left, its narration and notes; right, a grid of
 * live frames, one per stretch of narration (the same frames as kit/mo check). Frames
 * are the real timeline seeked to that moment and the stage cloned, so they always match
 * the current scenes/*.js. Clicking one jumps the Motion tab there.
 * Keys: 1 story · 2 storyboard · 3 motion. ?tab=storyboard opens on a tab.
 */
(function () {
  const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const fmt = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;

  // Just enough markdown for story.md: headings, lists, paragraphs, **bold**, *em*, `code`.
  function markdown(src) {
    const inline = (s) => esc(s)
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/(^|[^*])\*([^*]+)\*/g, "$1<em>$2</em>");
    const out = [];
    let list = null, para = [];
    const flush = () => {
      if (para.length) out.push(`<p>${inline(para.join(" "))}</p>`), (para = []);
      if (list) out.push(`</${list}>`), (list = null);
    };
    for (const raw of src.replace(/<!--[\s\S]*?-->/g, "").split("\n")) {
      const l = raw.trim();
      let m;
      if (!l) flush();
      else if ((m = l.match(/^(#{1,3})\s+(.*)$/))) { flush(); out.push(`<h${m[1].length}>${inline(m[2])}</h${m[1].length}>`); }
      else if ((m = l.match(/^(?:[-*]|(\d+)\.)\s+(.*)$/))) {
        const kind = m[1] ? "ol" : "ul";
        if (para.length) flush();
        if (list !== kind) { if (list) out.push(`</${list}>`); out.push(`<${kind}>`); list = kind; }
        out.push(`<li>${inline(m[2])}</li>`);
      } else { if (list) flush(); para.push(l); }
    }
    flush();
    return out.join("\n");
  }

  // Notes: paragraphs split by blank lines; "- " lines become a list.
  const paras = (v) => String(v).split(/\n\n+/).map((block) => {
    const lines = block.split("\n"), items = lines.filter((l) => l.startsWith("- "));
    const text = lines.filter((l) => !l.startsWith("- ")).join(" ");
    return (text ? `<p>${esc(text)}</p>` : "") + (items.length ? `<ul>${items.map((l) => `<li>${esc(l.slice(2))}</li>`).join("")}</ul>` : "");
  }).join("");

  function board({ tl, spans, stage, size, fit, data }) {
    const scenes = data.scenes || [];
    const spanOf = Object.fromEntries(spans.map((s) => [s.name, s]));

    // ---- tab bar ----
    const tabs = document.createElement("nav");
    tabs.className = "mo-tabs";
    const TABS = [["story", "Story"], ["storyboard", "Storyboard"], ["motion", "Motion"]];
    tabs.innerHTML = `<span class="mo-tabs-title">${esc(document.title)}</span>` +
      TABS.map(([k, n], i) => `<button data-tab="${k}"><kbd>${i + 1}</kbd>${n}</button>`).join("");
    document.body.appendChild(tabs);

    // ---- story ----
    const story = document.createElement("div");
    story.className = "mo-panel mo-story";
    story.innerHTML = `<article class="sb-doc">${data.story ? markdown(data.story)
      : `<p class="sb-empty">No story.md in this project.</p>`}</article>`;
    document.body.appendChild(story);

    // ---- storyboard ----
    const sb = document.createElement("div");
    sb.className = "mo-panel mo-board";
    const words = (s) => (s.match(/\S+/g) || []).length;
    const total = spans.length ? spans[spans.length - 1].end : 0;
    const allWords = scenes.reduce((n, s) => n + words(s.vo || ""), 0);

    let html = `<div class="sb-wrap">
      <header class="sb-top">
        <h1>Storyboard</h1>
        <div class="sb-meta"><span>${scenes.length} scene${scenes.length === 1 ? "" : "s"}</span>
          <span>${allWords} words</span><span>${total ? fmt(total) : `~${fmt(allWords / 2.5)}`}</span></div>
      </header>`;
    scenes.forEach((sc, si) => {
      const sp = spanOf[sc.name];
      const shots = sp?.shots || [];
      const conf = Object.entries(sc.conf || {}).map(([k, v]) => `<span class="sb-chip">${esc(k)} ${esc(v)}</span>`).join("");
      // Narration cut the same way as the frames, so the playing stretch can light up.
      const vo = shots.length && shots.some((x) => x.text)
        ? shots.map((x, i) => `<span class="sb-line" data-i="${i}">${esc(x.text)}</span>`).join(" ")
        : esc(sc.vo || "");
      const notes = (sc.fields || []).filter(([, v]) => v).map(([k, v]) => k === "NOTES"
        ? `<div class="sb-note">${paras(v)}</div>`
        : `<div class="sb-note"><span class="sb-k">${esc(k)}</span>${paras(v)}</div>`).join("");
      html += `<section class="sb-scene" data-scene="${esc(sc.name)}">
        <header class="sb-scene-head">
          <span class="sb-num">${String(si + 1).padStart(2, "0")}</span>
          <h2>${esc(sc.name)}</h2>
          <span class="sb-dim">${sp ? `${fmt(sp.start)}–${fmt(sp.end)} · ${(sp.end - sp.start).toFixed(1)}s` : "not built"} · ${words(sc.vo || "")} words</span>
          ${conf}
        </header>
        <div class="sb-cols">
          <div class="sb-text">
            ${sc.vo ? `<p class="sb-vo">${vo}</p>` : `<p class="sb-vo sb-silent">silent</p>`}
            ${notes ? `<div class="sb-notes">${notes}</div>` : ""}
          </div>
          <div class="sb-shots">${shots.map((x, i) => `
            <button class="sb-thumb" data-i="${i}" style="aspect-ratio:${size[0]} / ${size[1]}" title="${esc(x.text)}">
              <span class="sb-time">${fmt(x.start)}</span>
            </button>`).join("")}</div>
        </div>
      </section>`;
    });
    sb.innerHTML = html + `<p class="sb-foot">Edit storyboard.md, run <code>kit/mo sync</code> (voice/check/open run it too), then reload.</p></div>`;
    document.body.appendChild(sb);

    const cards = [...sb.querySelectorAll(".sb-scene")].flatMap((sec) => {
      const sp = spanOf[sec.dataset.scene];
      return [...sec.querySelectorAll(".sb-thumb")].map((thumb) => {
        const i = +thumb.dataset.i;
        return { thumb, g: sp.shots[i], line: sec.querySelector(`.sb-line[data-i="${i}"]`) };
      });
    });

    // Live frames: seek to each settled moment and clone the stage.
    function snapshots() {
      const was = !tl.paused() && tl.progress() < 1, t0 = tl.time();
      tl.pause();
      for (const c of cards) {
        c.thumb.querySelector(".stage")?.remove();
        tl.seek(c.g.t, false);
        const clone = stage.cloneNode(true);
        clone.querySelector(".mo-subs")?.remove();
        clone.removeAttribute("id");
        clone.classList.add("sb-clone");
        c.thumb.prepend(clone);
      }
      tl.seek(t0, false);
      if (was) tl.play();
      scaleThumbs();
    }
    const scaleThumbs = () => {
      for (const c of cards) {
        const cl = c.thumb.querySelector(".stage");
        if (cl) cl.style.transform = `scale(${c.thumb.clientWidth / size[0]})`;
      }
    };
    addEventListener("resize", scaleThumbs);

    for (const c of cards) c.thumb.onclick = () => {
      tl.pause();
      tl.seek(c.g.start, false);
      show("motion");
    };

    // Follow the playhead: light the current frame and its narration; scroll to it while playing.
    let cur = null;
    gsap.ticker.add(() => {
      if (tab !== "storyboard") return;
      const t = tl.time();
      const c = cards.find((x) => t >= x.g.start - 1e-3 && t < x.g.end - 1e-3) || null;
      if (c === cur) return;
      for (const el of [cur?.thumb, cur?.line]) el?.classList.remove("is-on");
      for (const el of [c?.thumb, c?.line]) el?.classList.add("is-on");
      cur = c;
      if (c && !tl.paused()) c.thumb.scrollIntoView({ block: "nearest", behavior: "smooth" });
    });

    // ---- switching ----
    let tab;
    function show(k) {
      tab = k;
      document.documentElement.dataset.tab = k;
      for (const b of tabs.querySelectorAll("button")) b.classList.toggle("is-on", b.dataset.tab === k);
      if (k === "storyboard") snapshots();
      try { localStorage.setItem("motion-tab", k); } catch {}
    }
    for (const b of tabs.querySelectorAll("button")) b.onclick = () => show(b.dataset.tab);
    addEventListener("keydown", (e) => {
      const k = { 1: "story", 2: "storyboard", 3: "motion" }[e.key];
      if (k && !e.metaKey && !e.ctrlKey && !e.altKey) { show(k); e.preventDefault(); }
    });

    let first = new URLSearchParams(location.search).get("tab");
    if (!first) try { first = localStorage.getItem("motion-tab"); } catch {}
    show(TABS.some(([k]) => k === first) ? first : "motion");
    const place = () => {
      const bar = document.querySelector(".mo-bar")?.offsetHeight ?? 0;
      for (const p of [story, sb]) Object.assign(p.style, { top: `${tabs.offsetHeight}px`, bottom: `${bar}px` });
    };
    place();
    addEventListener("resize", place);
    fit();
  }

  window.Motion.board = board;
})();
