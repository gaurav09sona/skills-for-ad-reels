// Claude Code terminal: a seek-driven recreation of a Claude Code session (pair with claude-code.css).
// Nothing here keeps time: term.render(ms) puts every element into its exact state for `ms`, so it
// is safe to call in any order, any number of times (h2v seek driver). term.play(duration) is a
// convenience autoplay for the browser / play-driver recording.
//
//   const term = ClaudeCode.create(container, { width: 900, height: 640, fontSize: 18, cwd: '~/app' });
//   term.script([ { at: 0, type: 'header' }, { at: 500, type: 'prompt', text: '…', submitAt: 1800 }, … ]);
//   window.seek = async ms => { await ClaudeCode.ready; term.render(ms); };
//
// See README.md next to this file for the full event reference.
window.ClaudeCode = (function () {
  'use strict';

  // ── small math (no dependency on any host kit) ──
  const clamp01 = x => x < 0 ? 0 : x > 1 ? 1 : x;
  const easeOut = t => 1 - Math.pow(1 - t, 3);
  const easeInOut = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const seg = (ms, start, dur, ease = easeOut) => dur <= 0 ? (ms >= start ? 1 : 0) : ease(clamp01((ms - start) / dur));

  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

  // Spinner glyphs in the order Claude Code cycles them (macOS), and the formatters it uses.
  const GLYPHS = ['·', '✢', '✳', '✶', '✻', '✽', '✻', '✶', '✳', '✢'];
  const glyph = ms => GLYPHS[Math.floor(Math.max(0, ms) / 120) % GLYPHS.length];
  const fmtS = s => s < 60 ? `${s}s` : `${Math.floor(s / 60)}m ${s % 60}s`;
  const fmtK = n => n < 1000 ? `${Math.round(n)}` : `${(n / 1000).toFixed(1)}k`;

  // Status-bar presets (strings as Claude Code prints them).
  const MODES = {
    bypass: '<span class="cc-pk">⏵⏵ bypass permissions on</span> <span class="cc-g">(shift+tab to cycle)</span>',
    acceptEdits: '<span class="cc-pu">⏵⏵ accept edits on</span> <span class="cc-g">(shift+tab to cycle)</span>',
    plan: '<span class="cc-te">⏸ plan mode on</span> <span class="cc-g">(shift+tab to cycle)</span>',
    default: '<span class="cc-g">? for shortcuts</span>',
    none: '',
  };

  // Pixel mascot traced from a recording's header.
  const MASCOT = `<svg viewBox="43 139 156 101" shape-rendering="crispEdges">
    <rect x="61" y="139" width="119" height="81"/><rect x="43" y="180" width="155" height="20"/>
    <rect x="70" y="220" width="9" height="20"/><rect x="80" y="220" width="9" height="20"/>
    <rect x="152" y="220" width="9" height="20"/><rect x="170" y="220" width="9" height="20"/>
    <rect class="eye" x="80" y="159" width="9" height="20"/><rect class="eye" x="152" y="159" width="9" height="20"/></svg>`;

  // ── rich text: **bold** and `code`, word-wrapped like the terminal ──
  // Returns { s, c }: the plain string and a per-character class array.
  function parseRich(text, plain) {
    if (plain) return { s: text, c: Array(text.length).fill('') };
    let s = '', c = [], bold = false, code = false;
    for (let i = 0; i < text.length; i++) {
      if (text.startsWith('**', i) && !code) { bold = !bold; i++; continue; }
      if (text[i] === '`') { code = !code; continue; }
      s += text[i]; c.push(code ? 'cc-code' : bold ? 'cc-b' : '');
    }
    return { s, c };
  }
  function runsHtml(s, c, from, to) {
    let out = '', i = from;
    while (i < to) {
      let j = i; while (j < to && c[j] === c[i]) j++;
      const t = esc(s.slice(i, j));
      out += c[i] ? `<span class="${c[i]}">${t}</span>` : t;
      i = j;
    }
    return out;
  }
  // Greedy word wrap of `text` (rich) into lines of `cols`, first line after `first`, the rest after `rest`.
  function wrapRich(text, cols, first, rest, plain = false) {
    const { s, c } = parseRich(text, plain);
    const lines = []; let i = 0, pre = first;
    while (i < s.length || !lines.length) {
      const room = Math.max(1, cols - pre.length);
      let end = Math.min(s.length, i + room);
      if (end < s.length) {
        const sp = s.lastIndexOf(' ', end);
        if (sp > i) end = sp;               // break at the last space that fits
      }
      lines.push(esc(pre) + runsHtml(s, c, i, end));
      i = end; while (s[i] === ' ') i++;
      pre = rest;
    }
    return lines;
  }
  // A block of prose: paragraphs (blank line = '\n\n'), "1. " / "- " list items with a hanging indent.
  function prose(text, cols, lead, bulletHtml, plain = false) {
    const out = [];
    text.split('\n').forEach((raw, n) => {
      if (!raw.trim()) { out.push(''); return; }
      const list = raw.match(/^(\s*)(\d+\.|[-*])\s+(.*)$/);
      const first = n === 0 ? lead : '  ';
      if (list) {
        const marker = `${'  ' + list[1]}${list[2]} `;
        const lines = wrapRich(list[3], cols, n === 0 ? lead + marker.slice(2) : marker, ' '.repeat(marker.length), plain);
        out.push(...lines);
      } else out.push(...wrapRich(raw, cols, first, '  ', plain));
    });
    if (bulletHtml && out.length) out[0] = bulletHtml + out[0].slice(lead.length);
    return out;
  }

  const DEFAULTS = {
    width: 900, height: 640,       // window size in CSS px
    fontSize: 18,                  // terminal font size; line height and chrome scale from it
    title: '◐ Claude Code',        // window title (the terminal's tab title)
    keys: '⌥⌘1',                  // terminal shortcut label in the title bar ('' hides it)
    version: '2.1.296',
    model: 'Opus 5.5 (1M context)',
    plan: 'Claude Max',
    cwd: '~/project',
    mode: 'bypass',                // status bar preset: bypass | acceptEdits | plan | default | none
    theme: 'dark',                 // 'dark' (sampled) | 'light' (approximate)
    appear: 140,                   // ms a new transcript line takes to fade/grow in (0 = instant)
    typeCps: 38,                   // typing speed for prompt mode 'type'
  };

  function create(container, options = {}) {
    const o = { ...DEFAULTS, ...options };
    const fs = o.fontSize, k = fs / 16, LH = Math.round(fs * 22 / 16);
    const PAD = 14 * k, TITLE = 34 * k, TOP = 12 * k, BOT = 12 * k, RULE = 1 + 20 * k;
    const COLS = Math.floor((o.width - 2 * PAD) / (fs * 0.6));   // JetBrains Mono advance = 0.6em

    const root = document.createElement('div');
    root.className = 'cc';
    if (o.theme && o.theme !== 'dark') root.dataset.ccTheme = o.theme;
    root.style.cssText += `;width:${o.width}px;height:${o.height}px;--cc-k:${k};--cc-fs:${fs}px;--cc-lh:${LH}px`;
    root.innerHTML = `<div class="cc-title"><i></i><i></i><i></i>${o.keys ? `<span class="cc-keys">${esc(o.keys)}</span>` : ''}<span class="cc-name"></span></div>
      <div class="cc-view"><div class="cc-scroll"></div></div>
      <div class="cc-bottom"><div class="cc-ln cc-spin"></div><div class="cc-rule"></div>
        <div class="cc-input"></div><div class="cc-rule"></div><div class="cc-ln cc-stat"></div></div>`;
    container.appendChild(root);
    const $ = sel => root.querySelector(sel);
    const nameEl = $('.cc-name'), view = $('.cc-view'), scroll = $('.cc-scroll');
    const spinEl = $('.cc-spin'), inputEl = $('.cc-input'), statEl = $('.cc-stat');
    view.style.top = (TITLE + TOP) + 'px';

    let items = [], events = [], prompts = [], spinners = [], highlights = [], titles = [], modes = [], tools = [];

    // A transcript item: `lines` (html strings) shown from time t. `after` inserts right after another item.
    function addItem(lines, t, { cls = '', lineCls = [], id, after, gap = false, head = false } = {}) {
      const el = document.createElement('div');
      el.className = 'cc-item';
      if (id) el.dataset.ccId = id;
      const all = (gap ? [''] : []).concat(lines);
      el.innerHTML = head ? '' : all.map((l, i) => {
        const lc = (i < (gap ? 1 : 0)) ? 'cc-gap' : [cls, lineCls[i - (gap ? 1 : 0)] || ''].join(' ').trim();
        return `<div class="cc-ln ${lc}">${l || ''}</div>`;
      }).join('');
      const it = { el, t, h: all.length * LH, id };
      if (after) { after.el.after(el); items.splice(items.indexOf(after) + 1, 0, it); }
      else { scroll.appendChild(el); items.push(it); }
      return it;
    }

    const toolLine = (ev) => {
      if (ev.text) return wrapRich(ev.text, COLS, '  ', '  ');
      const head = `**${ev.name}**` + (ev.args != null ? `(${ev.args})` : '');
      return wrapRich(head, COLS, '  ', '    ');
    };
    const resultLines = (res) => (res || []).map((r, i) => {
      const pre = i ? '     ' : '  ⎿  ';
      if (r && typeof r === 'object' && r.sign) {          // diff row: { n, sign: '+'|'-'|' ', code }
        const cls = r.sign === '+' ? 'cc-add' : r.sign === '-' ? 'cc-del' : '';
        const body = `${String(r.n ?? '').padStart(3)} ${r.sign}${r.html ?? esc(r.code ?? '')}`;
        return `<span class="cc-g">${pre}</span><span class="${cls}" style="display:inline-block;width:calc(100% - ${pre.length}ch)">${body}</span>`;
      }
      if (r && typeof r === 'object') return `<span class="cc-g">${pre}</span>${r.html}`;
      return `<span class="cc-g">${pre}${esc(r)}</span>`;
    });

    // ── compile the declarative script ──
    function script(list) {
      scroll.innerHTML = '';
      items = []; prompts = []; spinners = []; highlights = []; titles = []; modes = []; tools = [];
      events = list.map((e, i) => ({ ...e, _i: i })).sort((a, b) => (a.at - b.at) || (a._i - b._i));
      let first = true;
      const gapOf = (ev, def = true) => { const g = first ? false : (ev.gap ?? def); first = false; return g; };
      for (const ev of events) {
        switch (ev.type) {
          case 'header': {
            const it = addItem([], ev.at, { id: ev.id, head: true });
            it.el.classList.add('cc-head');
            it.el.style.height = (3 * LH) + 'px';
            it.el.innerHTML = `${MASCOT}<div class="cc-htxt">
              <div class="cc-ln"><span class="cc-w cc-b">Claude Code</span> <span class="cc-g">v${esc(ev.version ?? o.version)}</span></div>
              <div class="cc-ln cc-g"><span data-cc-id="model">${esc(ev.model ?? o.model)}</span> · ${esc(ev.plan ?? o.plan)}</div>
              <div class="cc-ln cc-g" data-cc-id="cwd">${esc(ev.cwd ?? o.cwd)}</div></div>`;
            it.h = 3 * LH; first = false;
            break;
          }
          case 'prompt': {
            const p = { ...ev };
            if (ev.submitAt != null) {
              const lines = prose(ev.text, COLS, '❯ ', null, true);   // user text is not markdown-rendered
              p.item = addItem(lines, ev.submitAt, { cls: 'cc-blk', id: ev.id, gap: gapOf(ev) });
            }
            prompts.push(p);
            break;
          }
          case 'tool': {
            const resultAt = ev.resultAt ?? ev.at + 700;
            const head = addItem(toolLine(ev), ev.at, { id: ev.id, gap: gapOf(ev) });
            const lns = head.el.querySelectorAll('.cc-ln');
            const firstLn = lns[lns.length - toolLine(ev).length];
            firstLn.innerHTML = '<span class="cc-bul">●</span>' + firstLn.innerHTML.slice(1);
            const doneHtml = ev.textDone ? wrapRich(ev.textDone, COLS, '  ', '  ') : null;
            let res = null;
            if (ev.result && ev.result.length) res = addItem(resultLines(ev.result), resultAt, { after: head, id: ev.id && ev.id + ':result' });
            tools.push({ ev, head, res, firstLn, resultAt, doneHtml, bul: firstLn.querySelector('.cc-bul'), status: ev.status || 'ok' });
            break;
          }
          case 'text': {
            const bullet = ev.bullet === false ? null : '<span class="cc-w">●</span> ';
            addItem(prose(ev.text, COLS, '  ', bullet), ev.at, { id: ev.id, gap: gapOf(ev) });
            break;
          }
          case 'summary':
            addItem(wrapRich(ev.text, COLS, '  ', '  ').map(l => `<span class="cc-g">${l}</span>`), ev.at, { id: ev.id, gap: gapOf(ev) });
            break;
          case 'done': {
            const t = ev.text ?? `${ev.verb ?? 'Worked'} for ${fmtS(ev.secs ?? 0)}${ev.suffix ?? ''}`;
            addItem([`<span class="cc-g">✻ ${esc(t)}</span>`], ev.at, { id: ev.id, gap: gapOf(ev) });
            break;
          }
          case 'lines':
            addItem(ev.lines.map(l => typeof l === 'object' ? l.html : l), ev.at,
              { id: ev.id, gap: gapOf(ev, false), lineCls: ev.lines.map(l => (typeof l === 'object' && l.cls) || '') });
            break;
          case 'spinner': spinners.push(ev); break;
          case 'title': titles.push(ev); break;
          case 'mode': modes.push(ev); break;
          case 'highlight': highlights.push(ev); break;
          default: console.warn('ClaudeCode: unknown event type', ev.type);
        }
      }
      return api;
    }

    const latest = (list, ms) => { let r = null; for (const e of list) if (e.at <= ms) r = e; return r; };

    // ── render: every visual state as a pure function of ms ──
    function render(ms) {
      // title + status bar
      const tEv = latest(titles, ms);
      nameEl.textContent = tEv ? tEv.text : o.title;
      const mEv = latest(modes, ms);
      let status = mEv ? (mEv.html ?? MODES[mEv.mode] ?? '') : (MODES[o.mode] ?? o.mode);

      // input box: the active (typed / pasted) prompt, if any
      let inputHtml = '', inputLines = 1;
      const blink = Math.floor(ms / 530) % 2 === 0 ? 1 : 0;
      const cur = `<span class="cc-cur" style="opacity:${blink}"></span>`;
      const active = prompts.filter(p => p.at <= ms && (p.submitAt == null || ms < p.submitAt)).pop();
      if (active) {
        if (active.mode === 'paste') {
          const n = active.pastedLines ?? active.text.split('\n').length - 1;
          inputHtml = `<div class="cc-ln"><span class="cc-g">❯ </span>[Pasted text #1 +${n} lines] ${cur}</div>`;
          status = '<span class="cc-g">  paste again to expand</span>';
        } else {
          const typed = active.mode === 'instant' ? active.text
            : active.text.slice(0, Math.floor((ms - active.at) / 1000 * (active.cps ?? o.typeCps)));
          const lines = [];
          typed.split('\n').forEach((para, i) => lines.push(...wrapRich(para, COLS, i ? '  ' : '❯ ', '  ', true)));
          lines[lines.length - 1] += cur;
          inputLines = lines.length;
          inputHtml = lines.map((l, i) => `<div class="cc-ln">${i === 0 ? '<span class="cc-g">❯</span>' + l.slice(1) : l}</div>`).join('');
        }
      } else inputHtml = `<div class="cc-ln"><span class="cc-g">❯ </span>${cur}</div>`;
      inputEl.innerHTML = inputHtml;
      statEl.innerHTML = status;

      // spinner: glyph · verb · (elapsed · ↓ tokens)
      const sp = spinners.filter(s => s.at <= ms && (s.end == null || ms < s.end)).pop();
      if (sp) {
        const dur = (sp.end ?? ms) - sp.at;
        const q = sp.end != null && dur > 0 ? clamp01((ms - sp.at) / dur) : 0;
        const qe = sp.ease === 'inOut' ? easeInOut(q) : q;
        const secs = Math.floor(sp.elapsed ? sp.elapsed[0] + (sp.elapsed[1] - sp.elapsed[0]) * qe : (ms - sp.at) / 1000);
        let verb = sp.verb ?? 'Working';
        if (sp.verbs) for (const [t, v] of sp.verbs) if (ms >= t) verb = v;
        if (!verb.endsWith('…')) verb += '…';
        const tok = sp.tokens ? ` · ↓ ${fmtK(sp.tokens[0] + (sp.tokens[1] - sp.tokens[0]) * qe)} tokens` : '';
        const meta = secs >= 3 ? ` <span class="cc-g">(${fmtS(secs)}${tok}${sp.thinking ? ' · thinking' : ''})</span>` : '';
        spinEl.innerHTML = `<span class="cc-or">${glyph(ms - sp.at)} ${esc(verb)}</span>${meta}`;
      } else spinEl.innerHTML = '';

      // tool bullets: blink while running, then green (ok) / red (err)
      for (const t of tools) {
        const running = ms < t.resultAt;
        // a collapsed group ("Searching for 2 patterns…") settles into a gray summary line with no bullet
        if (t.doneHtml && !running && !t._done) { swapToolText(t, t.doneHtml.map(l => `<span class="cc-g">${l}</span>`), false); t._done = true; }
        if (t.doneHtml && running && t._done) { swapToolText(t, toolLine(t.ev), true); t._done = false; }
        if (t.bul) t.bul.className = 'cc-bul ' + (running ? (Math.floor((ms - t.ev.at) / 500) % 2 ? 'cc-d' : 'cc-g') : t.status === 'err' ? 'cc-err' : 'cc-ok');
      }

      // layout: transcript grows from the top, scrolls once it overflows
      const bottomH = LH * (2 + inputLines) + 2 * RULE + BOT;
      const viewH = o.height - TITLE - TOP - bottomH - 14 * k;
      view.style.height = viewH + 'px';
      let total = 0;
      for (const it of items) {
        const p = seg(ms, it.t, o.appear);
        it.el.style.display = p > 0 ? '' : 'none';
        it.el.style.opacity = p;
        it.el.style.height = p > 0 ? it.h * p + 'px' : '0px';
        total += it.h * p;
      }
      scroll.style.transform = `translateY(${-Math.max(0, total - viewH)}px)`;

      // highlights: a wash on the target, optional dimming of everything else
      root.querySelectorAll('.cc-hlt').forEach(el => { el.classList.remove('cc-hlt'); el.style.backgroundImage = ''; });
      let dim = 0; const keep = new Set();
      for (const h of highlights) {
        const fade = h.fade ?? 240;
        const p = seg(ms, h.at, fade, easeInOut) * (h.until == null ? 1 : 1 - seg(ms, h.until, fade * 2, easeInOut));
        if (p <= 0) continue;
        for (const el of root.querySelectorAll(`[data-cc-id="${h.target}"]`)) {
          const targets = el.classList.contains('cc-item') ? el.querySelectorAll('.cc-ln:not(.cc-gap)') : [el];
          targets.forEach(t => {
            t.classList.add('cc-hlt');
            const c = `color-mix(in srgb, var(--cc-hl) ${Math.round(p * 100)}%, transparent)`;
            t.style.backgroundImage = `linear-gradient(${c}, ${c})`;
          });
          keep.add(el.closest('.cc-item'));
        }
        if (h.dim) dim = Math.max(dim, h.dim * p);
      }
      if (dim > 0) for (const it of items) if (!keep.has(it.el)) it.el.style.opacity = parseFloat(it.el.style.opacity) * (1 - dim);
      return api;
    }

    // Swap a tool's header text in place (same line count: keep textDone as long as text).
    function swapToolText(t, lines, bullet) {
      const lns = [...t.head.el.querySelectorAll('.cc-ln:not(.cc-gap)')];
      lns.forEach((ln, i) => { ln.innerHTML = lines[i] ?? ''; });
      if (bullet) lns[0].innerHTML = '<span class="cc-bul">●</span>' + lns[0].innerHTML.slice(1);
      t.bul = bullet ? lns[0].querySelector('.cc-bul') : null;
    }

    // Browser autoplay (never during h2v seek capture). Returns a stop function.
    function play(duration, { loop = false } = {}) {
      if (window.__SCRUB__) return () => {};
      let start = null, stopped = false;
      requestAnimationFrame(function tick(now) {
        if (stopped) return;
        if (start === null) start = now;
        let ms = now - start;
        if (loop) ms %= duration; else ms = Math.min(ms, duration);
        render(ms);
        if (loop || ms < duration) requestAnimationFrame(tick);
      });
      return () => { stopped = true; };
    }

    const api = { root, cols: COLS, lineHeight: LH, script, render, play, find: id => [...root.querySelectorAll(`[data-cc-id="${id}"]`)] };
    if (o.script) script(o.script);
    return api;
  }

  const ready = (document.fonts && document.fonts.load)
    ? Promise.all([document.fonts.load('16px "CC Mono"'), document.fonts.load('700 16px "CC Mono"')]).catch(() => {})
    : Promise.resolve();

  return { create, ready, esc, fmtS, fmtK, glyph, wrap: wrapRich, MODES };
})();
