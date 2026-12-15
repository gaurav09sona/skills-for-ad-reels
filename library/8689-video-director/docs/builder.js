/* In-browser storyboard builder. A line-by-line port of render(), sound_lines(), check_board() and the
 * helpers in scripts/storyboard.py. The model table, hints and examples are embedded by scripts/site.py
 * (one source of truth); tests/test_site.py compares this file's output with the Python for every
 * example and model. No dependencies, no cookies, no storage. */
(function (root) {
  "use strict";
  var D = null; // {models, order, hints, defaultNegative, examples, checkedOn}
  var FILL = "[[fill:";

  // ---------------------------------------------------------------- helpers (storyboard.py)
  function trim(s) { return (s == null ? "" : String(s)).trim(); }
  function end(s) {
    s = trim(s);
    if (!s) return "";
    return ".!?\"'".indexOf(s.charAt(s.length - 1)) > -1 ? s : s + ".";
  }
  function cap(s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }
  function wc(s) { s = trim(s); return s ? s.split(/\s+/).length : 0; }
  function clen(s) { return Array.from(s).length; }
  function num(x) { return String(x); }
  function fmtT(a, b) {
    function f(x) { return Number.isInteger(x) ? String(x) : x.toFixed(1); }
    return f(a) + "-" + f(b) + "s";
  }
  function beatGrid(duration, step) {
    step = step || 2;
    var n = Math.max(1, Math.ceil(duration / step)), out = [];
    for (var i = 0; i < n; i++) {
      out.push([i * step, i === n - 1 ? duration : Math.min(duration, (i + 1) * step)]);
    }
    return out;
  }
  function beatBodies(board) {
    return board.beats.map(function (b) { return [end(b.action || ""), end(b.camera || "")]; });
  }
  function beatsSentences(board) {
    var bodies = beatBodies(board);
    return board.beats.map(function (b, i) {
      var action = bodies[i][0], cam = bodies[i][1];
      var parts = [cap(action), cam ? "Camera: " + cam : ""].filter(Boolean).join(" ");
      return fmtT(b.t[0], b.t[1]) + ": " + parts;
    });
  }
  function mergedBeats(board, joiner) {
    joiner = joiner || "Then";
    return beatBodies(board).map(function (p, i) {
      var s = i === 0 ? cap(p[0]) : joiner + " " + p[0];
      if (p[1]) s += " Camera: " + p[1];
      return s;
    }).join(" ");
  }
  function soundLines(board, model) {
    var s = board.sound || {};
    var amb = trim(s.ambience), fx = trim(s.fx), dlg = trim(s.dialogue);
    if (!(amb || fx || dlg)) return [];
    if (D.models[model].audio === "none") return [];
    var parts = [];
    if (amb) parts.push("Ambience: " + end(amb));
    if (fx) parts.push("Sound effects: " + end(fx));
    if (dlg) parts.push("Dialogue: " + end(dlg));
    return ["Audio. " + parts.join(" ")];
  }
  function durationsText(m) {
    var ds = m.durations, seq = ds.length > 4;
    for (var i = 1; seq && i < ds.length; i++) if (ds[i] !== ds[i - 1] + 1) seq = false;
    return seq ? ds[0] + "-" + ds[ds.length - 1] + " s" : ds.join("/") + " s";
  }
  function truthy(x) { return !!x; }

  // ---------------------------------------------------------------- render
  function render(board, model) {
    var m = D.models[model];
    var style = cap(end(board.style || "")), lens = cap(end(board.lens || "")), light = cap(end(board.light || ""));
    var look = [style, lens, light].filter(truthy).join(" ");
    var subject = trim(board.subject).replace(/\.+$/, "");
    var opener = cap(end(trim(board.setting) ? subject + " in " + trim(board.setting) : subject));
    var beats = beatsSentences(board);
    var physics = trim(board.physics) ? "Motion: " + end(board.physics) : "";
    var sound = soundLines(board, model);
    var negTerms = (board.negative || []).slice();
    var notes = [], imageLine = "", lines, prompt, negative;
    if (board.mode === "i2v" && trim(board.image_ref)) imageLine = "Start frame: " + end(board.image_ref);

    if (model === "kling") {
      lines = [opener, look];
      if (imageLine) lines.push(imageLine);
      lines = lines.concat(beats, [physics], sound);
      prompt = lines.filter(truthy).join(" ");
      negative = negTerms.join(", ");
      notes.push("Paste the negative list into Kling's separate negative prompt field, not the prompt.");
      notes.push("Multi-shot: Kling 3.0 follows the timed beats as shots; for one continuous take, drop the timestamps.");
    } else if (model === "veo") {
      lines = [opener, look];
      if (imageLine) lines.push(imageLine);
      lines = lines.concat(["One continuous take over " + num(board.duration_s) + " seconds. " + mergedBeats(board), physics], sound);
      prompt = lines.filter(truthy).join(" ");
      var dlg = (board.sound || {}).dialogue;
      if (dlg && trim(dlg)) {
        ["subtitles", "captions"].forEach(function (t) { if (negTerms.indexOf(t) < 0) negTerms.push(t); });
      }
      negative = negTerms.join(", ");
      notes.push("Put the negative list in the negativePrompt field as plain nouns; Veo ignores 'no X' inside the prompt.");
      notes.push("Dialogue goes in quotes with a speaker: Veo generates the voice and lip sync from it.");
    } else if (model === "wan") {
      lines = [opener, lens, light];
      if (imageLine) lines.push(imageLine);
      lines = lines.concat([mergedBeats(board), physics], sound);
      prompt = lines.filter(truthy).join(" ");
      negative = negTerms.join(", ");
      notes.push("Prompt field is limited to 800 characters and the negative field to 500; the check command enforces both.");
    } else if (model === "seedance") {
      var bodies = beatBodies(board), shots = [];
      board.beats.forEach(function (b, i) {
        shots.push("Shot " + (i + 1) + " (" + fmtT(b.t[0], b.t[1]) + "): " + cap(bodies[i][0]) + (bodies[i][1] ? " Camera: " + bodies[i][1] : ""));
      });
      lines = [opener, look];
      if (imageLine) lines.push(imageLine);
      lines = lines.concat(shots, [physics], sound);
      if (negTerms.length) lines.push("Avoid: " + negTerms.join(", ") + ".");
      prompt = lines.filter(truthy).join(" ");
      negative = "";
      notes.push("Seedance has no separate negative field; the list is appended as an 'Avoid:' sentence.");
    } else if (model === "runway") {
      var firstCam = trim(board.beats[0].camera).replace(/\.+$/, "");
      lines = [];
      if (firstCam) lines.push(cap(firstCam) + ":");
      lines = lines.concat([opener, mergedBeats(board, "Then"), physics, style]);
      prompt = lines.filter(truthy).join(" ");
      negative = "";
      notes.push("Runway reads positive phrasing only: the negative list is dropped, say what should be there instead.");
      notes.push("Gen-4 is image-to-video first: give it the start frame; Gen-4.5 also takes text only.");
      if (board.mode === "i2v" && board.image_ref) notes.push("Start frame: " + board.image_ref);
    } else {
      lines = [opener, look];
      if (imageLine) lines.push(imageLine);
      lines = lines.concat(beats, [physics], sound);
      prompt = lines.filter(truthy).join(" ");
      negative = negTerms.join(", ");
    }
    prompt = prompt.replace(/\s+/g, " ").trim();
    return { prompt: prompt, negative: negative, notes: notes, label: m.label, model: model };
  }

  // ---------------------------------------------------------------- check
  var REQUIRED = ["title", "idea", "mode", "duration_s", "aspect", "subject", "setting", "lens", "light", "beats",
    "physics", "sound", "negative"];

  function checkBoard(board, model) {
    var errors = [], warns = [], i;
    REQUIRED.forEach(function (k) { if (!(k in board)) errors.push("missing field: " + k); });
    if (errors.length) return { errors: errors, warns: warns };
    var raw = JSON.stringify(board);
    if (raw.indexOf(FILL) > -1) errors.push(raw.split(FILL).length - 1 + " unfilled [[fill: ...]] slot(s) remain");
    if (board.mode !== "t2v" && board.mode !== "i2v") errors.push("mode must be t2v or i2v, got '" + board.mode + "'");
    var d = board.duration_s;
    if (typeof d !== "number" || !isFinite(d) || d <= 0) {
      errors.push("duration_s must be a positive number");
      return { errors: errors, warns: warns };
    }
    var beats = board.beats;
    if (!Array.isArray(beats) || !beats.length) {
      errors.push("beats must be a non-empty list");
      return { errors: errors, warns: warns };
    }
    var expect = 0;
    beats.forEach(function (b, idx) {
      var n = idx + 1, t = b.t;
      if (!(Array.isArray(t) && t.length === 2)) { errors.push("beat " + n + ": t must be [start, end]"); return; }
      var s = t[0], e = t[1];
      if (Math.abs(s - expect) > 1e-6) errors.push("beat " + n + " starts at " + num(s) + "s, expected " + num(expect) + "s (beats must be contiguous)");
      if (e <= s) errors.push("beat " + n + ": end must be after start");
      if (e - s > 4) warns.push("beat " + n + " is " + num(e - s) + "s long; beats over 4 s usually read as two events, split it");
      if (!trim(b.action)) errors.push("beat " + n + ": action is empty");
      else if (wc(b.action) > 45) warns.push("beat " + n + ": action is " + wc(b.action) + " words; models follow short, concrete beats better");
      expect = e;
    });
    if (Math.abs(expect - d) > 1e-6) errors.push("beats end at " + num(expect) + "s but duration_s is " + num(d) + "s");
    if (board.mode === "i2v" && !trim(board.image_ref)) errors.push("mode is i2v but image_ref is empty: describe the start frame");
    if (!Array.isArray(board.negative)) errors.push("negative must be a list of short terms");
    else board.negative.forEach(function (n) {
      if (/^\s*(no|not|don'?t|without|avoid)\b/i.test(n)) warns.push("negative term '" + n + "': list the thing itself, not 'no thing' (models read the noun)");
    });
    var s2 = board.sound;
    if (s2 != null && (typeof s2 !== "object" || Array.isArray(s2))) errors.push("sound must be an object {ambience, fx, dialogue} or null");

    if (model) {
      var m = D.models[model];
      if (m.durations.indexOf(d) < 0) {
        var near = m.durations[0];
        m.durations.forEach(function (x) { if (Math.abs(x - d) < Math.abs(near - d)) near = x; });
        warns.push(m.label + ": " + num(d) + "s is not an available length (" + durationsText(m) + "); nearest is " + near + "s, re-time the beats");
      }
      if (m.aspects.indexOf(board.aspect) < 0) warns.push(m.label + ": aspect " + board.aspect + " not offered (" + m.aspects.join(", ") + ")");
      if (m.modes.indexOf(board.mode) < 0) warns.push(m.label + ": mode " + board.mode + " not offered");
      var sd = s2 || {};
      var hasSound = !!(s2 && ["ambience", "fx", "dialogue"].some(function (k) { return trim(sd[k]); }));
      if (hasSound && m.audio === "none") warns.push(m.label + " has no native audio: the sound block is dropped from the prompt, add audio in the edit");
      if (trim((s2 || {}).dialogue) && m.audio === "native" && model === "veo") warns.push("Veo tends to burn in subtitles when there is dialogue: 'subtitles, captions' are added to the negative field");
      if (board.negative.length && m.negative === "none") warns.push(m.label + " ignores negative prompts: the negative list is dropped, phrase what you want instead");
      var cuts = [];
      beats.forEach(function (b, idx) {
        if (/\b(cut to|cut:|new angle|cuts? to|hard cut)\b/i.test((b.camera || "") + " " + (b.action || ""))) cuts.push(idx + 1);
      });
      if (cuts.length && !m.multishot) warns.push(m.label + " is single-shot: beat " + cuts.join(", ") + " asks for a cut, which it cannot do; merge it into the previous beat or change the angle gradually");
      var r = render(board, model), plen = clen(r.prompt);
      if (m.prompt_max && plen > m.prompt_max) errors.push(m.label + ": prompt is " + plen + " characters, limit is " + m.prompt_max);
      else if (m.prompt_soft && plen > m.prompt_soft) warns.push(m.label + ": prompt is " + plen + " characters; over ~" + m.prompt_soft + " the model starts ignoring detail");
      if (r.negative && m.negative_max && clen(r.negative) > m.negative_max) errors.push(m.label + ": negative prompt is " + clen(r.negative) + " characters, limit is " + m.negative_max);
    }
    return { errors: errors, warns: warns };
  }

  // ---------------------------------------------------------------- hints (cmd_new)
  function suggest(idea) {
    var low = String(idea || "").toLowerCase();
    var hints = { lens: "", camera: "", light: "", physics: "", sound: null };
    D.hints.forEach(function (h) {
      if (new RegExp(h.re).test(low)) {
        Object.keys(h.h).forEach(function (k) { if (!hints[k]) hints[k] = h.h[k]; });
      }
    });
    return hints;
  }

  var api = { setData: function (d) { D = d; }, render: render, checkBoard: checkBoard, suggest: suggest,
    beatGrid: beatGrid, fmtT: fmtT, durationsText: durationsText };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (typeof document === "undefined") return;
  root.VDBuilder = api;

  // ---------------------------------------------------------------- page (browser only)
  var $ = function (id) { return document.getElementById(id); };
  var form = $("vd-form");
  var dataEl = $("vd-data");
  if (!form || !dataEl) return;
  D = JSON.parse(dataEl.textContent);

  var state = { model: "kling", example: form.getAttribute("data-example") || "custom" };
  var renderTimer = null, pending = false;
  function track(ev, props) { if (root.vdTrack) root.vdTrack(ev, props); }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }

  function beatRow(i, b) {
    var n = i + 1;
    return '<div class="vd-beat">' +
      '<div class="vd-beat-t"><input type="number" step="any" min="0" class="vd-ts" aria-label="Beat ' + n + ' start, seconds" value="' + esc(b.t[0]) + '">' +
      '<span aria-hidden="true">to</span><input type="number" step="any" min="0" class="vd-te" aria-label="Beat ' + n + ' end, seconds" value="' + esc(b.t[1]) + '"><span aria-hidden="true">s</span></div>' +
      '<textarea rows="2" class="vd-action" aria-label="Beat ' + n + ' action" placeholder="What happens">' + esc(b.action || "") + '</textarea>' +
      '<textarea rows="2" class="vd-camera" aria-label="Beat ' + n + ' camera" placeholder="One camera move">' + esc(b.camera || "") + '</textarea>' +
      '<button type="button" class="vd-rm" aria-label="Remove beat ' + n + '">&times;</button></div>';
  }
  function setBeats(beats) {
    $("vd-beats").innerHTML = beats.map(function (b, i) { return beatRow(i, b); }).join("");
  }
  function readBeats() {
    return [].map.call(document.querySelectorAll("#vd-beats .vd-beat"), function (row) {
      return { t: [parseFloat(row.querySelector(".vd-ts").value), parseFloat(row.querySelector(".vd-te").value)],
        action: row.querySelector(".vd-action").value, camera: row.querySelector(".vd-camera").value };
    });
  }
  function retime() {
    var beats = readBeats(), d = parseFloat($("vd-duration").value);
    if (!(d > 0) || !beats.length) return;
    var grid = beatGrid(d, 2), n = beats.length, t = grid;
    if (grid.length !== n) {
      t = [];
      for (var i = 0; i < n; i++) {
        var a = i === 0 ? 0 : Math.round(i * d / n * 10) / 10, b = i === n - 1 ? d : Math.round((i + 1) * d / n * 10) / 10;
        t.push([a, b]);
      }
    }
    beats.forEach(function (b, i) { b.t = t[i]; });
    setBeats(beats);
  }
  function negList() {
    return $("vd-negative-in").value.split(/[\n,]+/).map(function (x) { return x.trim(); }).filter(Boolean);
  }
  function readBoard() {
    var mode = $("vd-mode").value;
    return {
      title: state.example !== "custom" && D.examples[state.example] ? D.examples[state.example].title : "Custom storyboard",
      idea: $("vd-idea").value, mode: mode, duration_s: parseFloat($("vd-duration").value), aspect: $("vd-aspect").value,
      style: $("vd-style").value, subject: $("vd-subject").value, setting: $("vd-setting").value, lens: $("vd-lens").value,
      light: $("vd-light").value, beats: readBeats(), physics: $("vd-physics").value,
      sound: { ambience: $("vd-amb").value, fx: $("vd-fx").value, dialogue: $("vd-dlg").value },
      negative: negList(), image_ref: mode === "i2v" ? $("vd-image").value : "", notes: ""
    };
  }
  function writeBoard(b) {
    $("vd-idea").value = b.idea || ""; $("vd-mode").value = b.mode; $("vd-duration").value = b.duration_s;
    $("vd-aspect").value = b.aspect; $("vd-style").value = b.style || ""; $("vd-subject").value = b.subject || "";
    $("vd-setting").value = b.setting || ""; $("vd-lens").value = b.lens || ""; $("vd-light").value = b.light || "";
    $("vd-physics").value = b.physics || ""; var s = b.sound || {};
    $("vd-amb").value = s.ambience || ""; $("vd-fx").value = s.fx || ""; $("vd-dlg").value = s.dialogue || "";
    $("vd-negative-in").value = (b.negative || []).join(", "); $("vd-image").value = b.image_ref || "";
    setBeats(b.beats); syncMode();
  }
  function syncMode() { $("vd-image-wrap").hidden = $("vd-mode").value !== "i2v"; }

  // builder-only extras: empty fields (check_board does not require them)
  function emptyWarnings(board) {
    var w = [];
    [["idea", "idea"], ["subject", "subject"], ["setting", "setting"], ["lens", "lens"], ["light", "light"], ["physics", "physics"]].forEach(function (p) {
      if (!trim(board[p[0]])) w.push("The " + p[1] + " field is empty; the prompt is weaker without it.");
    });
    if (!board.negative.length) w.push("The negative list is empty.");
    return w;
  }

  // display layer: the table keeps storyboard.py's label; the site shows a friendlier one
  function dn(x) { return String(x).split("Generic (any model)").join("Other models"); }

  function panelHtml(board, model) {
    var m = D.models[model], r = render(board, model), c = checkBoard(board, model), len = clen(r.prompt), h = "";
    var over = m.prompt_max && len > m.prompt_max;
    var lim = m.prompt_max ? " / " + m.prompt_max + " chars" : (m.prompt_soft ? " chars (soft limit ~" + m.prompt_soft + ")" : " chars");
    h += '<div class="vd-row"><h3>Prompt for ' + esc(dn(m.label)) + '</h3></div>';
    h += '<pre id="vd-prompt" tabindex="0">' + esc(r.prompt) + '</pre>';
    h += '<p class="vd-actions"><button type="button" class="btn btn-sm btn-copy" data-copy="vd-prompt" data-kind="prompt" data-model="' + model + '" data-label="Copy prompt">Copy prompt</button><span class="vd-count' + (over ? " bad" : "") + '">' + len + lim + '</span></p>';
    if (m.negative === "field") {
      var nl = clen(r.negative), nover = m.negative_max && nl > m.negative_max;
      h += '<div class="vd-row"><h3>Negative prompt field</h3><span class="vd-count' + (nover ? " bad" : "") + '">' + nl + (m.negative_max ? " / " + m.negative_max : "") + ' characters</span></div>';
      h += '<pre id="vd-negative" tabindex="0">' + esc(r.negative || "(empty)") + '</pre>';
      if (r.negative) h += '<p class="vd-actions"><button type="button" class="btn btn-sm btn-ghost btn-copy" data-copy="vd-negative" data-kind="negative" data-model="' + model + '" data-label="Copy negative">Copy negative</button></p>';
    }
    if (r.notes.length) h += '<h3>Notes</h3><ul class="vd-notes">' + r.notes.map(function (n) { return "<li>" + esc(dn(n)) + "</li>"; }).join("") + "</ul>";
    var items = c.errors.map(function (e) { return '<li class="vd-err"><b>\u2715 Does not fit</b> ' + esc(dn(e)) + "</li>"; })
      .concat(c.warns.map(function (e) { return '<li class="vd-warn"><b>! Check</b> ' + esc(dn(e)) + "</li>"; }))
      .concat(emptyWarnings(board).map(function (e) { return '<li class="vd-warn"><b>! Empty</b> ' + esc(e) + "</li>"; }));
    h += "<h3>Checks</h3>" + (items.length ? '<ul class="vd-checks">' + items.join("") + "</ul>" : '<p class="vd-ok">No problems found for ' + esc(dn(m.label)) + ".</p>");
    return h;
  }

  function update() {
    var board = readBoard();
    $("vd-panel").innerHTML = panelHtml(board, state.model);
    D.order.forEach(function (k) {
      var c = checkBoard(board, k), t = document.querySelector('.vd-tab[data-model="' + k + '"]');
      t.classList.toggle("has-err", c.errors.length > 0);
      t.classList.toggle("has-warn", !c.errors.length && c.warns.length > 0);
      var lab = dn(D.models[k].label), st = c.errors.length ? "does not fit this storyboard" : (c.warns.length ? "worth a check" : "no problems");
      t.title = lab + ": " + st; t.setAttribute("aria-label", lab + ": " + st);
    });
  }
  function scheduleRender() {
    update(); pending = true; clearTimeout(renderTimer);
    renderTimer = setTimeout(flushRender, 2000);
  }
  function flushRender() {
    clearTimeout(renderTimer);
    if (!pending) return;
    pending = false;
    track("tool_used", { action: "render", model: state.model, example: state.example });
  }
  function custom() { state.example = "custom"; $("vd-example").value = ""; }

  function selectModel(k, fromUser) {
    state.model = k;
    [].forEach.call(document.querySelectorAll(".vd-tab"), function (t) { t.setAttribute("aria-selected", String(t.getAttribute("data-model") === k)); t.tabIndex = t.getAttribute("data-model") === k ? 0 : -1; });
    update();
    if (fromUser) track("tool_used", { action: "model_tab", model: k, example: state.example });
  }
  function loadExample(slug, source) {
    var ex = D.examples[slug];
    if (!ex) return false;
    state.example = slug; writeBoard(ex); $("vd-example").value = slug; $("vd-status").textContent = "Loaded: " + ex.title + ".";
    update(); pending = false;
    track("tool_used", { action: "load_example", example: slug, source: source });
    return true;
  }

  form.addEventListener("submit", function (e) { e.preventDefault(); });
  form.addEventListener("input", function (e) {
    var t = e.target;
    if (t.id === "vd-example") return;
    if (t.id === "vd-duration") retime();
    if (t.id === "vd-mode") syncMode();
    custom(); scheduleRender();
  });
  form.addEventListener("change", function (e) {
    if (e.target.id === "vd-example") { if (e.target.value) loadExample(e.target.value, "select"); }
    else if (e.target.id === "vd-mode") { syncMode(); }
  });
  form.addEventListener("click", function (e) {
    var t = e.target;
    if (t.closest(".vd-rm")) {
      var rows = document.querySelectorAll("#vd-beats .vd-beat");
      if (rows.length > 1) { t.closest(".vd-beat").remove(); retime(); custom(); scheduleRender(); }
    } else if (t.id === "vd-add") {
      var b = readBeats(); b.push({ t: [0, 0], action: "", camera: "" }); setBeats(b); retime(); custom(); scheduleRender();
    } else if (t.id === "vd-suggest") {
      var hints = suggest($("vd-idea").value), filled = [];
      [["lens", "vd-lens"], ["light", "vd-light"], ["physics", "vd-physics"]].forEach(function (p) {
        if (hints[p[0]] && !trim($(p[1]).value)) { $(p[1]).value = hints[p[0]]; filled.push(p[0]); }
      });
      if (hints.sound && !trim($("vd-amb").value) && !trim($("vd-fx").value) && !trim($("vd-dlg").value)) {
        $("vd-amb").value = hints.sound.ambience || ""; $("vd-fx").value = hints.sound.fx || ""; $("vd-dlg").value = hints.sound.dialogue || ""; filled.push("sound");
      }
      var cam = document.querySelector("#vd-beats .vd-camera");
      if (hints.camera && cam && !trim(cam.value)) { cam.value = hints.camera; filled.push("first-beat camera"); }
      $("vd-status").textContent = filled.length ? "Suggested from your idea: " + filled.join(", ") + ". Only empty fields are filled." : "Nothing to suggest: no keyword matched, or the matching fields are already filled.";
      custom(); update();
      track("tool_used", { action: "suggest_from_idea", filled: filled.length });
    }
  });
  var out = $("vd-out");
  out.addEventListener("click", function (e) {
    var tab = e.target.closest(".vd-tab");
    if (tab) { selectModel(tab.getAttribute("data-model"), true); return; }
    if (e.target.closest("[data-copy]")) flushRender();
  });
  out.addEventListener("keydown", function (e) {
    var tabs = [].slice.call(document.querySelectorAll(".vd-tab")), i = tabs.indexOf(document.activeElement);
    if (i < 0 || (e.key !== "ArrowRight" && e.key !== "ArrowLeft")) return;
    var nx = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
    nx.focus(); selectModel(nx.getAttribute("data-model"), true); e.preventDefault();
  });

  // init: the server rendered the form and the Kling prompt; re-render from the form so both agree
  var q = {};
  location.search.replace(/^\?/, "").split("&").forEach(function (kv) { var p = kv.split("="); if (p[0]) q[p[0]] = decodeURIComponent((p[1] || "").replace(/\+/g, " ")); });
  if (q.model && D.models[q.model]) state.model = q.model;
  if (q.example && D.examples[q.example]) loadExample(q.example, "link");
  selectModel(state.model, false);
})(typeof window !== "undefined" ? window : this);
