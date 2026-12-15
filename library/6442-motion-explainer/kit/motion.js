/* Motion kit core: stage, scenes, one master GSAP timeline, scrubber, voice/music/sfx sync.
 *
 * index.html
 *   Motion.film(["title", "idea", "chart", "end"], { fps: 60, badge: { ep, series, topic } })
 *
 * scenes/<name>.js
 *   Motion.scene("idea", {
 *     html: `...`,          // optional layer of markup this scene adds to the stage
 *     css: `...`,           // optional styles
 *     over: false,          // true: the layer goes on top of what's showing instead of replacing it
 *     build(tl, { q, el, word, sfx, music }) { tl.add(M.title(q(".head")), word("idea") - 0.2) },
 *   })
 *
 * A scene is a chunk of the film with one voice clip, edited and re-voiced as a
 * unit. There are no sections inside it: word("forty-two") is the time a word is
 * spoken (word(w, after) the first w after the word `after`, word(w, 2) the second),
 * and every position is a number. A scene with html adds a layer, which by default
 * fades out whatever layers were showing; without html it keeps animating what's
 * already on stage. sfx(name, t) and music(level, t, ramp) place sound (sounds.conf).
 *
 * Inside build(), tl is the scene's own timeline starting at 0. Its labels are:
 *   start      the scene start (0)
 *   voice      when the narration starts (after `lead`, default 0.4s)
 *   end        the narration's end
 * The scene lasts as long as its animations or its narration + hold, whichever
 * is longer (or `duration` for a silent scene, e.g. the title and end cards).
 *
 * URL params
 *   ?clean             hide the scrubber (for screen recording)
 *   ?render            no scrubber, no autoplay, stage at 1:1 (used by render.py)
 *   ?scene=idea,chart  build only these scenes (fast iteration)
 *   ?format=vertical   1080×1920 (also: landscape [default], square)
 *   ?t=12.5 | ?t=idea | ?t=idea+=4.5   open at a time or scene label
 *   ?cc                show subtitles (also the CC button / "c" key; render.py --cc burns them in)
 *   ?paused  ?mute
 */
(function () {
  const KIT = document.currentScript.src.replace(/[^/]*$/, "");
  const q = new URLSearchParams(location.search);
  const params = {
    clean: q.has("clean"),
    render: q.has("render"),
    paused: q.has("paused"),
    mute: q.has("mute"),
    format: q.get("format") || "landscape",
    scene: q.get("scene"),
    t: q.get("t"),
    cc: q.has("cc"),
  };

  // Shared timing so every piece feels related.
  const style = {
    ease: "power3.out",
    easeIn: "power2.in",
    easeInOut: "power2.inOut",
    dur: { xs: 0.25, s: 0.45, m: 0.8, l: 1.4, xl: 2.2 },
    stagger: 0.06,
  };

  const FORMATS = { landscape: [1920, 1080], vertical: [1080, 1920], square: [1080, 1080] };
  const defs = {};

  let stage, size, tl, fps = 60;
  const clips = []; // { kind: voice|music|sfx, scene, name, src, at, duration, vol, audio, pending }
  // Music bed: base level, how far it drops under the voice, fade-out at the end (render.py matches).
  const MUSIC = { vol: 0.32, duck: 0.4, fade: 3 };

  function fit() {
    if (params.render) { stage.style.transform = "none"; return; }
    const bar = params.clean ? 0 : document.querySelector(".mo-bar")?.offsetHeight ?? 172;
    const top = params.clean ? 0 : document.querySelector(".mo-tabs")?.offsetHeight ?? 0;
    const s = Math.min(innerWidth / size[0], (innerHeight - bar - top) / size[1]);
    const x = (innerWidth - size[0] * s) / 2;
    const y = top + (innerHeight - bar - top - size[1] * s) / 2;
    stage.style.transform = `translate(${x}px, ${y}px) scale(${s})`;
  }

  const fmtTime = (t) => {
    const m = Math.floor(t / 60);
    return `${m}:${(t - m * 60).toFixed(2).padStart(5, "0")}`;
  };

  // Every seek fires callbacks (suppressEvents = false): counters and other
  // onUpdate-driven moves need them, or a jump leaves stale text behind.

  // 12.5, "label", "label+=0.4", "label-=1" -> seconds on timeline `on`.
  function timeOf(x, on = tl) {
    if (x == null || x === "") return 0;
    if (typeof x === "number") return x;
    const m = String(x).match(/^(.*?)(?:([+-])=(\d*\.?\d+))?$/);
    if (m && m[1] in on.labels) return on.labels[m[1]] + (m[2] ? (m[2] === "-" ? -1 : 1) * parseFloat(m[3]) : 0);
    const n = parseFloat(x);
    if (!Number.isFinite(n)) console.warn(`[motion] unknown time or label "${x}"`);
    return Number.isFinite(n) ? n : 0;
  }

  const norm = (w) => w.toLowerCase().replace(/[^\p{L}\p{N}']/gu, "");

  function loadScript(src) {
    return new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = src;
      s.onload = resolve;
      s.onerror = () => reject(new Error(`could not load ${src}`));
      document.head.appendChild(s);
    });
  }

  // While a clip plays, the audio is the master clock and the timeline follows
  // it. Audio is only seeked when a clip starts or the playhead jumps; nudging
  // a playing <audio> is what makes it sound glitchy.
  // The bed's automation level at time t: each key ramps from the previous level over its ramp.
  function musicLevel(keys, t) {
    let lv = 1;
    for (const k of keys || []) {
      if (t < k.t) break;
      lv = t >= k.t + k.ramp ? k.level : lv + (k.level - lv) * ((t - k.t) / k.ramp);
    }
    return lv;
  }
  Object.assign(window, { __musicLevel: musicLevel });

  function syncAudio() {
    const running = !tl.paused() && tl.progress() < 1;
    const talking = clips.some((c) => c.kind === "voice" && tl.time() >= c.at && tl.time() < c.at + c.duration);
    for (const c of clips) {
      const a = c.audio;
      const want = tl.time() - c.at + (c.offset || 0);
      if (c.kind === "music") {
        // Duck under the voice and fade out over the last FADE seconds (render.py mixes the same way).
        const fade = Math.min(1, Math.max(0, (c.at + c.duration - tl.time()) / MUSIC.fade));
        const auto = musicLevel(c.keys, tl.time());
        c.level = (c.level ?? c.vol) + (((talking ? c.vol * MUSIC.duck : c.vol) * fade * auto) - (c.level ?? c.vol)) * 0.08;
        a.volume = Math.max(0, Math.min(1, c.level));
      } else a.volume = Math.max(0, Math.min(1, c.vol ?? 1));
      const on = running && want >= (c.offset || 0) && want < (c.offset || 0) + c.duration;
      if (!on) {
        if (!a.paused) a.pause();
        continue;
      }
      if (c.pending) continue; // play() in flight: leave it alone
      if (a.paused) {
        a.currentTime = want;
        c.pending = true;
        a.play().then(
          () => { c.pending = false; },
          (e) => { c.pending = false; if (e.name === "NotAllowedError") tl.pause(); } // autoplay blocked: click play
        );
        continue;
      }
      const drift = want - a.currentTime;
      if (Math.abs(drift) > 0.5) a.currentTime = want; // playhead jumped (label click)
      else if (c.kind === "voice" && Math.abs(drift) > 0.04) tl.time(c.at + a.currentTime - (c.offset || 0), false);
    }
  }

  // Subtitles: each scene's words grouped into short lines (sentence ends,
  // pauses, ~42 chars). Shown over the stage; driven by the playhead so it
  // also works when render.py seeks frame by frame.
  const cc = { on: false, lines: [], el: null, cur: null };

  function buildCC(spans) {
    for (const s of spans) {
      if (!s.voice) continue;
      const at = s.start + s.lead;
      let line = null;
      for (const [i, w] of s.voice.words.entries()) {
        const prev = s.voice.words[i - 1];
        const brk = !line
          || /[.?!]["')]?$/.test(prev.w)                        // sentence end
          || (/[,:;—]$/.test(prev.w) && line.text.length >= 18) // phrase end, once the line has some length
          || w.start - prev.end > 0.6                           // a pause
          || (line.text + " " + w.w).length > 42;
        if (brk) {
          line = { t0: at + w.start, t1: at + w.end, text: w.w, words: [] };
          cc.lines.push(line);
        } else {
          line.text += " " + w.w;
          line.t1 = at + w.end;
        }
        line.words.push({ w: w.w, t0: at + w.start, t1: at + w.end });
      }
    }
    cc.el = document.createElement("div");
    cc.el.className = "mo-subs";
    stage.appendChild(cc.el);
  }

  // The current line, with the word being spoken highlighted and the spoken ones solid
  // (karaoke style). Rebuilt only when the line or the current word changes.
  function updateCC() {
    if (!cc.el) return;
    const t = tl.time();
    const line = cc.on ? cc.lines.find((l, i) => t >= l.t0 && t < Math.min(l.t1 + 0.4, cc.lines[i + 1]?.t0 ?? Infinity)) : null;
    let k = -1;
    if (line) for (let i = 0; i < line.words.length; i++) if (t >= line.words[i].t0 - 0.03) k = i;
    const key = line ? `${cc.lines.indexOf(line)}:${k}` : "";
    if (key === cc.cur) return;
    cc.cur = key;
    const esc = (x) => x.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c]);
    cc.el.innerHTML = line ? `<span>${line.words.map((w, i) =>
      `<em class="${i === k ? "is-now" : i < k ? "is-said" : ""}">${esc(w.w)}</em>`).join(" ")}</span>` : "";
  }

  // Editor-style timeline: ruler, scene blocks, tag blocks, voice words, playhead.
  function scrubber(spans) {
    const dur = tl.duration();
    const labels = Object.entries(tl.labels).sort((a, b) => a[1] - b[1]);
    const sceneLabels = labels.filter(([n]) => !n.includes("."));
    const pct = (t) => `${(t / dur) * 100}%`;
    const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
    const shots = spans.flatMap((s) => s.shots);

    const bar = document.createElement("div");
    bar.className = "mo-bar";
    bar.innerHTML = `
      <div class="mo-head">
        <button class="mo-play" title="Play/pause (space)">▶</button>
        <span class="mo-time"></span>
        <span class="mo-where"></span>
        <button class="mo-ccbtn" title="Subtitles (c)">CC</button>
        <button class="mo-mutebtn" title="Mute (m)"></button>
        <span class="mo-keys">space play · ←→ 1s · ,. frame · [ ] frame · { } scene · c subtitles · m mute</span>
      </div>
      <div class="mo-tl">
        <div class="mo-names"><div></div><div>scene</div><div>voice</div>${clips.some((c) => c.kind === "music") ? "<div>music</div>" : ""}${clips.some((c) => c.kind === "sfx") ? "<div>sfx</div>" : ""}</div>
        <div class="mo-lanes">
          <div class="mo-ruler"></div>
          <div class="mo-lane mo-scenes"></div>
          <div class="mo-lane mo-voice"></div>
          ${clips.some((c) => c.kind === "music") ? `<div class="mo-lane mo-music"></div>` : ""}
          ${clips.some((c) => c.kind === "sfx") ? `<div class="mo-lane mo-sfx"></div>` : ""}
          <div class="mo-playhead"><i></i></div>
        </div>
      </div>`;
    document.body.appendChild(bar);
    fit();

    const $b = (s) => bar.querySelector(s);
    const play = $b(".mo-play"), time = $b(".mo-time"), where = $b(".mo-where");
    const lanes = $b(".mo-lanes"), head = $b(".mo-playhead");

    const block = (cls, start, end, name, i) =>
      `<div class="${cls} ${i % 2 ? "is-alt" : ""}" style="left:${pct(start)};width:${pct(end - start)}" title="${esc(name)}"><b>${esc(name)}</b></div>`;
    $b(".mo-scenes").innerHTML = spans.map((s, i) => block("mo-block", s.start, s.end, s.name, i)).join("");

    const draw = () => {
      const W = lanes.clientWidth, pxPerS = W / dur;
      // Ruler: a tick step that keeps labels ≥ ~60px apart.
      const step = [0.5, 1, 2, 5, 10, 15, 30, 60].find((s) => s * pxPerS >= 60) || 120;
      let html = "";
      for (let t = 0; t <= dur + 1e-6; t += step / 2) {
        const major = Math.abs(t / step - Math.round(t / step)) < 1e-6;
        html += `<i class="${major ? "is-major" : ""}" style="left:${pct(t)}"></i>`;
        if (major) html += `<u style="left:${pct(t)}">${step < 1 ? fmtTime(t).replace(/0$/, "") : fmtTime(t).replace(/\.\d+$/, "")}</u>`;
      }
      $b(".mo-ruler").innerHTML = html;

      $b(".mo-voice").innerHTML = spans.filter((s) => s.voice).map((s) =>
        `<div class="mo-clip ${s.voice.estimated ? "is-est" : ""}" style="left:${pct(s.start + s.lead)};width:${pct(s.voice.duration)}" title="${esc(s.voice.text)}"><b>${s.voice.estimated ? "not voiced (estimate)" : "voice"} · ${esc(s.name)}</b></div>`).join("");
      const music = $b(".mo-music"), fx = $b(".mo-sfx");
      if (music) music.innerHTML = clips.filter((c) => c.kind === "music").map((c) =>
        `<div class="mo-clip mo-clip-music" style="left:${pct(c.at)};width:${pct(c.duration)}"><b>music</b></div>` +
        (c.keys || []).map((k) => `<i class="mo-mkey" style="left:${pct(k.t)}" title="music → ${k.level} at ${k.t.toFixed(2)}s"></i>`).join("")).join("");
      if (fx) fx.innerHTML = clips.filter((c) => c.kind === "sfx").map((c) =>
        `<div class="mo-clip mo-clip-sfx" style="left:${pct(c.at)};width:max(${pct(c.duration)}, 3px)" title="${esc(c.name)} · ${c.at.toFixed(2)}s"><b>${esc(c.name)}</b></div>`).join("");
    };
    draw();
    addEventListener("resize", draw);

    // Click or drag anywhere in the lanes to scrub.
    const seekAt = (e) => {
      const r = lanes.getBoundingClientRect();
      tl.seek(Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * dur, false);
    };
    lanes.addEventListener("pointerdown", (e) => {
      tl.pause();
      lanes.setPointerCapture(e.pointerId);
      seekAt(e);
      const move = (ev) => seekAt(ev);
      const up = () => { lanes.removeEventListener("pointermove", move); lanes.removeEventListener("pointerup", up); };
      lanes.addEventListener("pointermove", move);
      lanes.addEventListener("pointerup", up);
    });

    const toggle = () => {
      if (tl.paused() || !tl.isActive()) {
        if (tl.progress() >= 1) tl.seek(0, false);
        tl.play();
      } else tl.pause();
    };
    const step = (dt) => { tl.pause(); tl.seek(Math.max(0, Math.min(dur, tl.time() + dt)), false); };
    const jumpList = shots.map((x) => ["", x.start]);
    const jump = (dir, list) => {
      const now = tl.time();
      const ts = list.map((l) => l[1]);
      const t = dir > 0 ? ts.find((x) => x > now + 1e-3) : [...ts].reverse().find((x) => x < now - 0.25);
      tl.seek(t ?? (dir > 0 ? dur : 0), false);
    };
    play.onclick = toggle;
    const ccBtn = $b(".mo-ccbtn");
    const setCC = (on) => {
      cc.on = on;
      ccBtn.classList.toggle("is-on", on);
      try { localStorage.setItem("motion-cc", on ? "1" : ""); } catch {}
      updateCC();
    };
    ccBtn.onclick = () => setCC(!cc.on);
    let saved = false;
    try { saved = !!localStorage.getItem("motion-cc"); } catch {}
    setCC(params.cc || saved);

    const ICON_ON = `<svg viewBox="0 -960 960 960" width="18" height="18" fill="currentColor"><path d="M560-131v-82q90-26 145-100t55-168q0-94-55-168T560-749v-82q124 28 202 125.5T840-481q0 127-78 224.5T560-131ZM120-360v-240h160l200-200v640L280-360H120Zm440 40v-322q47 22 73.5 66t26.5 96q0 51-26.5 94.5T560-320ZM400-606l-86 86H200v80h114l86 86v-252ZM300-480Z"/></svg>`;
    const ICON_OFF = `<svg viewBox="0 -960 960 960" width="18" height="18" fill="currentColor"><path d="M792-56 671-177q-25 16-53 27.5T560-131v-82q14-5 27.5-10t25.5-12L480-368v208L280-360H120v-240h128L56-792l56-56 736 736-56 56Zm-8-232-58-58q17-31 25.5-65t8.5-70q0-94-55-168T560-749v-82q124 28 202 125.5T840-481q0 53-14.5 102T784-288ZM650-422l-90-90v-130q47 22 73.5 66t26.5 96q0 15-2.5 29.5T650-422ZM480-592 376-696l104-104v208Zm-80 238v-94l-72-72H200v80h114l86 86Zm-36-130Z"/></svg>`;
    const muteBtn = $b(".mo-mutebtn");
    const setMute = (on) => {
      for (const c of clips) if (c.audio) c.audio.muted = on;
      muteBtn.innerHTML = on ? ICON_OFF : ICON_ON;
      muteBtn.classList.toggle("is-on", on);
      try { localStorage.setItem("motion-mute", on ? "1" : ""); } catch {}
    };
    let muted = false;
    muteBtn.onclick = () => setMute((muted = !muted));
    try { muted = params.mute || !!localStorage.getItem("motion-mute"); } catch { muted = params.mute; }
    setMute(muted);

    addEventListener("keydown", (e) => {
      const k = e.key;
      if (k === " ") toggle();
      else if (k === "ArrowLeft") step(e.shiftKey ? -5 : -1);
      else if (k === "ArrowRight") step(e.shiftKey ? 5 : 1);
      else if (k === ",") step(-1 / fps);
      else if (k === ".") step(1 / fps);
      else if (k === "[") jump(-1, jumpList);
      else if (k === "]") jump(1, jumpList);
      else if (k === "{") jump(-1, sceneLabels);
      else if (k === "}") jump(1, sceneLabels);
      else if (k === "c") setCC(!cc.on);
      else if (k === "m") setMute((muted = !muted));
      else if (k === "Home") { tl.pause(); tl.seek(0, false); }
      else if (k === "End") { tl.pause(); tl.seek(dur, false); }
      else return;
      e.preventDefault();
    });

    const sceneEls = [...bar.querySelectorAll(".mo-scenes .mo-block")];
    gsap.ticker.add(() => {
      const t = tl.time();
      const inSpan = (a, b) => t >= a - 1e-3 && t < b - 1e-3;
      play.textContent = !tl.paused() && tl.progress() < 1 ? "❚❚" : "▶";
      time.textContent = `${fmtTime(t)} / ${fmtTime(dur)}`;
      head.style.left = pct(t);
      spans.forEach((s, i) => sceneEls[i].classList.toggle("is-on", inSpan(s.start, s.end)));
      const s = spans.find((x) => inSpan(x.start, x.end));
      where.textContent = s?.name || "";
      updateCC();
    });
  }

  function scene(name, def) { defs[name] = def; }

  // Storyboard frames for a scene: its narration cut at sentence ends into stretches of at
  // least SHOT_MIN seconds (at most SHOT_MAX of them). Each frame is the settled moment just
  // before the next stretch starts. Used by the Storyboard tab and kit/mo check.
  const SHOT_MIN = 5, SHOT_MAX = 6, SETTLE = 0.6;
  function shotsOf(v, lead, len) {
    const segs = [];
    if (v?.words?.length) {
      let cur = null;
      for (const w of v.words) {
        if (!cur) cur = { start: segs.length ? lead + w.start : 0, words: [] };
        cur.words.push(w.w);
        if (/[.!?]["”']?$/.test(w.w)) { segs.push(cur); cur = null; }
      }
      if (cur) segs.push(cur);
    } else segs.push({ start: 0, words: [] });
    segs.forEach((g, i) => (g.end = segs[i + 1]?.start ?? len));
    // Merge short stretches into the previous one, then the closest pairs until there are few enough.
    const out = [];
    for (const g of segs) {
      const last = out[out.length - 1];
      if (last && last.end - last.start < SHOT_MIN) { last.end = g.end; last.words.push(...g.words); }
      else out.push(g);
    }
    if (out.length > 1 && out[out.length - 1].end - out[out.length - 1].start < SHOT_MIN) {
      const g = out.pop(), last = out[out.length - 1]; last.end = g.end; last.words.push(...g.words);
    }
    while (out.length > SHOT_MAX) {
      let k = 0;
      for (let i = 1; i < out.length - 1; i++) if (out[i].end - out[i - 1].start < out[k + 1].end - out[k].start) k = i - 1;
      const b = out.splice(k + 1, 1)[0]; out[k].end = b.end; out[k].words.push(...b.words);
    }
    return out.map((g) => ({ start: g.start, end: g.end, t: Math.max(g.start, g.end - SETTLE), text: g.words.join(" ") }));
  }

  async function film(names, opts = {}) {
    fps = opts.fps || 60;
    gsap.registerPlugin(
      ...[window.SplitText, window.DrawSVGPlugin, window.MorphSVGPlugin, window.MotionPathPlugin].filter(Boolean)
    );
    gsap.defaults({ ease: style.ease, duration: style.dur.m });

    stage = document.querySelector(opts.stage || ".stage");
    const formats = Object.assign({}, FORMATS, opts.formats);
    if (!formats[params.format]) params.format = "landscape";
    size = formats[params.format];
    stage.style.width = `${size[0]}px`;
    stage.style.height = `${size[1]}px`;
    stage.dataset.format = params.format;
    document.documentElement.classList.toggle("is-clean", params.clean || params.render);
    document.documentElement.classList.toggle("is-render", params.render);
    fit();
    addEventListener("resize", fit);

    // A scene in the storyboard that has no .js yet gets a placeholder card, so the
    // Story/Storyboard tabs still open mid-project. Renders still fail loudly.
    for (const n of names) {
      try { await loadScript(`scenes/${n}.js`); }
      catch (e) {
        if (params.render) throw e;
        console.warn(`[motion] scenes/${n}.js not written yet, showing a placeholder`);
        scene(n, {
          html: `<div style="position:absolute;inset:0;display:grid;place-content:center;text-align:center;gap:16px">
            <div class="label dim">scene</div><div class="h1">${n}</div>
            <div class="small">scenes/${n}.js not written yet</div></div>`,
          build() {},
        });
      }
    }
    let voice = null;
    try { await loadScript("out/voice.js"); voice = window.VOICE; } catch { /* no voiceover yet */ }
    // Word-count timing from `kit/mo sync`, for scenes not voiced yet (silent, no audio).
    let estimate = null;
    try { await loadScript("out/estimate.js"); estimate = window.ESTIMATE; } catch { /* not synced yet */ }

    // Music and sound effects from `kit/mo sound` (sounds.conf).
    let sounds = {};
    try { await loadScript("out/sound.js"); sounds = window.SOUNDS || {}; } catch { /* none yet */ }

    const only = params.scene ? params.scene.split(",") : null;
    const active = names.filter((n) => !only || only.includes(n));
    for (const n of names) if (!defs[n]) throw new Error(`scenes/${n}.js didn't call Motion.scene("${n}", …)`);

    // All layers and styles go in before fonts settle, so SplitText measures final markup.
    const layers = {};
    for (const n of names) {
      const d = defs[n];
      if (d.css) {
        const st = document.createElement("style");
        st.dataset.scene = n;
        st.textContent = d.css;
        document.head.appendChild(st);
      }
      if (d.html != null) {
        const el = document.createElement("section");
        el.className = `scene s-${n}`;
        el.dataset.scene = n;
        el.innerHTML = d.html;
        stage.appendChild(el);
        layers[n] = el;
      }
    }
    await document.fonts.ready;
    // Optional async setup per scene (three.js scene, Vega view, map style + tiles…):
    // runs once its layer is in the DOM, and is awaited before any timeline is built.
    for (const n of names) if (defs[n].setup) await defs[n].setup({ el: layers[n] || stage, stage, params });
    gsap.set(Object.values(layers), { autoAlpha: 0 });

    // Torn-paper filter for the .paper class (kit/motion.css), shared by every scene.
    stage.insertAdjacentHTML("afterbegin", `<svg class="mo-defs" width="0" height="0" aria-hidden="true"><defs>
      <filter id="mo-torn" x="-6%" y="-12%" width="112%" height="124%">
        <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="4" seed="7" result="n"/>
        <feDisplacementMap in="SourceGraphic" in2="n" scale="16" xChannelSelector="R" yChannelSelector="G"/></filter></defs></svg>`);
    // Series badge (film option `badge`): on every scene except cards (`card: true`).
    let badge = null;
    if (opts.badge) {
      const b = opts.badge, e = (x) => String(x ?? "").replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c]);
      stage.insertAdjacentHTML("beforeend", `<div class="mo-badge">${b.ep ? `<b>${e(b.ep)}</b>` : ""}${b.series ? `<span>${e(b.series)}</span>` : ""}${b.topic ? `<i>${e(b.topic)}</i>` : ""}</div>`);
      badge = stage.querySelector(".mo-badge");
      gsap.set(badge, { autoAlpha: 0 });
    }

    const sel = gsap.utils.selector(stage);
    tl = gsap.timeline({ paused: true });
    let t = 0;
    let showing = []; // layers currently visible
    const musicKeys = []; // music(level, at) automation from the scenes
    const spans = []; // for the timeline UI

    for (const [i, n] of active.entries()) {
      const d = defs[n];
      // A voice clip whose text no longer matches the storyboard is stale: time the scene from the estimate.
      const flat = (s) => (s || "").replace(/\s+/g, " ").trim();
      const vo = voice?.scenes?.[n], es = estimate?.scenes?.[n];
      const v = (vo && (!es || flat(vo.text) === flat(es.text)) ? vo : es) || null;
      if (v?.estimated) console.info(`[motion] ${n}: ${vo ? "voice is stale" : "no voice yet"}, using estimated timing`);
      const lead = d.lead ?? opts.lead ?? 0.4;
      const hold = d.hold ?? opts.hold ?? 0.6;
      const el = layers[n] || null;

      const st = gsap.timeline();
      st.addLabel("start", 0);
      if (v) {
        st.addLabel("voice", lead);
        st.addLabel("end", lead + v.duration);
      }
      // Tags are named sections. One on the very first word starts with the
      // scene rather than with the voice.
      const tagT = {};
      for (const [g, gt] of Object.entries(v?.tags || {})) tagT[g] = gt === 0 ? 0 : lead + gt;
      Object.assign(tagT, d.tags); // silent scenes: tags: { intro: 0, idea: 4 }
      for (const [g, gt] of Object.entries(tagT)) st.addLabel(g, gt);

      // word("three") is the first "three"; word("electricity", "heater") the first one after "heater";
      // word("two", 2) the second "two". (A label name for `after` still works for old projects.)
      const word = (w, after) => {
        if (!v) return 0;
        let from = 0;
        if (typeof after === "number") {
          const all = v.words.filter((x) => norm(x.w) === norm(w));
          if (!all[after - 1]) console.warn(`[motion] word "${w}" #${after} not found in ${n}'s voiceover`);
          return lead + (all[after - 1] || all[0] || { start: 0 }).start;
        } else if (after != null && st.labels[after] != null) from = st.labels[after] - lead;
        else if (after != null) {
          const a = v.words.find((x) => norm(x.w) === norm(after));
          if (!a) console.warn(`[motion] word "${after}" not found in ${n}'s voiceover`);
          from = a ? a.start : 0;
        }
        const hit = v.words.find((x) => x.start >= from - 1e-3 && norm(x.w) === norm(w));
        if (!hit) console.warn(`[motion] word "${w}" not found in ${n}'s voiceover`);
        return lead + (hit ? hit.start : from);
      };

      // Layer in. A new layer replaces whatever is showing unless it's an overlay.
      if (el) {
        const fade = d.fade ?? opts.fade ?? 0.45;
        if (!d.over && showing.length) tl.to(showing, { autoAlpha: 0, duration: fade * 0.8, ease: style.easeIn }, t);
        if (i === 0) tl.set(el, { autoAlpha: 1 }, t);
        else tl.fromTo(el, { autoAlpha: 0 }, { autoAlpha: 1, duration: fade, ease: style.ease }, t);
        showing = d.over ? [...showing, el] : [el];
      }
      if (badge) tl.to(badge, { autoAlpha: d.card ? 0 : 1, duration: i === 0 ? 0 : 0.45 }, t);

      // sfx("fan", time, { vol, dur }) places a sound effect from sounds.conf at a scene time.
      // music(level, time, ramp) shapes the bed: 0 drops it out, 1 is normal, 1.4 swells. Each call
      // ramps from the level before it over `ramp` seconds (default 0.8).
      const music = (level, at, ramp = 0.8) => { musicKeys.push({ t: t + at, level, ramp }); };
      const sfx = (name, at, o = {}) => {
        const s = sounds[name];
        if (!s) { if (Object.keys(sounds).length) console.warn(`[motion] sound "${name}" isn't in out/sound.js (kit/mo sound)`); return; }
        clips.push({ kind: "sfx", scene: n, name, src: s.src, at: t + at, duration: Math.min(s.duration, o.dur ?? s.duration), vol: o.vol ?? 0.6 });
      };
      await d.build(st, { el, q: sel, word, sfx, music, voice: v, lead, style, params, M: Motion.moves, name: n });
      // GSAP shifts every child when something is placed before 0 (e.g. "intro-=0.5" on the first
      // tag), which leaves tweens half-played across the whole film.
      if (st.labels.start > 1e-6) console.warn(`[motion] ${n}: something is placed before the scene starts (a "-=" on the first tag?); use "start" instead`);

      const len = Math.max(st.duration(), v ? lead + v.duration + hold : 0, d.duration || 0);
      tl.add(st, t);
      tl.addLabel(n, t);
      for (const [g, gt] of Object.entries(st.labels)) if (g !== "start") tl.addLabel(`${n}.${g}`, t + gt);
      if (v && !v.estimated) clips.push({ kind: "voice", scene: n, name: n, src: `out/voice/${n}.mp3`, at: t + lead, duration: v.duration, vol: 1 });
      spans.push({ name: n, start: t, end: t + len, lead, voice: v, shots: shotsOf(v, lead, len).map((x) => ({ ...x, start: t + x.start, end: t + x.end, t: t + x.t })) });
      t += len;
    }
    tl.to({}, { duration: opts.tail ?? 0.5 }, t); // hold the last frame
    // GSAP treats a seek to exactly 0 as "before" everything set at 0, which leaves frame 0 blank.
    const seekRaw = tl.seek.bind(tl);
    tl.seek = (x, suppress) => seekRaw(typeof x === "number" ? Math.max(x, 1e-4) : x, suppress);
    if (sounds.music && opts.music !== false && !only)
      clips.push({ kind: "music", name: "music", src: sounds.music.src, at: 0, duration: Math.min(sounds.music.duration, tl.duration()), vol: opts.musicVol ?? MUSIC.vol, keys: musicKeys.sort((a, b) => a.t - b.t) });

    buildCC(spans);
    cc.on = params.cc;
    tl.seek(timeOf(params.t), false);

    window.tl = tl;
    window.motion = {
      ready: true,
      fps,
      size,
      duration: tl.duration(),
      labels: { ...tl.labels },
      shots: spans.flatMap((s) => s.shots.map((x, i) => ({ scene: s.name, i: i + 1, t: x.t }))),
      scenes: active,
      audio: clips.map(({ kind, scene, name, src, at, duration, vol, keys }) => ({ kind, scene, name, src: new URL(src, location.href).href, at, duration, vol, keys })),
      music: MUSIC,
      seek: (x) => { tl.seek(x, false); updateCC(); },
    };

    if (params.render) return;
    for (const c of clips) { c.audio = new Audio(c.src); c.audio.preload = "auto"; c.audio.muted = params.mute; }
    gsap.ticker.add(syncAudio);
    if (!params.clean) {
      scrubber(spans);
      // Story / Storyboard / Motion tabs, when the project has a storyboard (kit/mo sync writes out/storyboard.js).
      try {
        await loadScript("out/storyboard.js");
        await loadScript(`${KIT}board.js`);
        Motion.board({ tl, spans, stage, size, fit, timeOf, updateCC, data: window.STORYBOARD });
      } catch (e) { if (window.STORYBOARD) console.warn(`[motion] storyboard tabs: ${e.message}`); }
    }
    if (!params.paused && !params.t) tl.play();
  }

  window.Motion = { film, scene, style, params, timeOf: (x) => timeOf(x) };
})();
