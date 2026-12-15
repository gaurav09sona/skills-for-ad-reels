#!/usr/bin/env python3
"""
card_shots.py — the card SHOT library (分镜预设) + word-time index for
build-timeline.py. stdlib only; imported as a sibling module.

WHY THIS EXISTS (the pr-to-video lesson, translated to our architecture):
pr-to-video's per-frame richness comes from BLUEPRINTS — time-coded whole-shot
templates with [slots] and a signature move — instantiated per frame by an LLM
worker (~130k tokens/frame). We bake the same dramaturgy into COMPILER PRESETS
instead: a card declares `"shot": {"key", "slots", "params"}` in storyboard.json
and this module expands it into a deterministic multi-scene GSAP sequence.
Richness stops depending on per-run improvisation; output stays byte-reproducible.

Doctrine baked into every shot (see card-contract.md 动效哲学):
  · reveals are BACK-LOADED — the payoff slot defaults into the card's back
    ~50%, and any slot can be cued to the SPOKEN WORD (atWord) instead;
  · smooth beats bouncy — power3/expo defaults, back.out only on the one
    sanctioned accent per shot;
  · ends on a HELD READ — no drift tail; stillness after landing is intended.

Seek-safety contract (same as build-timeline.py): fromTo with explicit ends,
finite repeats only, transform/filter/opacity/clip-path/strokeDashoffset only.

SHOT CATALOG (key → intent · required slots · optional slots):
  number-landing   一个数字是主角 · number · kicker/label/underline/detail/chips
  list-cascade     清单/证据逐条落 · items · kicker/title/badge
  quote-hold       金句/留白（呼吸帧）· quote · attribution
  compare-split    左右对比开书 · left,right · verdict
  mechanism-draw   机制图：画线连点 · nodes · center/edges/label
  token-cycle      固定句式换词 hook · tokens · line/accent（params.count!）
  headline-stack   多拍宣言逐拍换场 · beats · payoff（params.count!）

Slot spec forms (in storyboard.json):
  "number": "big-stat"                              → element id
  "detail": {"id": "d1", "atWord": "自动化"}         → reveal cued to the word
  "detail": {"id": "d1", "atWord": "自动化", "offset": -0.15}
Children-based slots (items/chips/nodes/tokens/beats) target `#id > *`.
"""

import json


# ── word-time index ─────────────────────────────────────────────────────────
class WordIndex:
    """Char-level time index over transcript.json — the same model as
    interflowvideo-copy's motion_sync.mjs: concatenate punctuation-stripped
    words, linear per-char interpolation inside each word. resolve(phrase)
    returns the ABSOLUTE second the speaker starts saying that phrase."""

    PUNCT = set("，。？！、；：“”‘’（）()《》〈〉…—·,.!?;:\"' \n\t\r-～~")

    def __init__(self, transcript_path=None):
        self.text = ""
        self.times = []
        if not transcript_path:
            return
        try:
            data = json.load(open(transcript_path, encoding="utf-8"))
        except Exception:
            return
        for w in data.get("words") or []:
            raw = str(w.get("word") or w.get("text") or "")
            t = "".join(ch for ch in raw if ch not in self.PUNCT)
            if not t:
                continue
            try:
                start = float(w["start"])
                end = float(w.get("end", start))
            except Exception:
                continue
            n = len(t)
            dur = max(end - start, 0.0)
            for i in range(n):
                self.times.append(start + dur * i / n)
            self.text += t

    def resolve(self, phrase, t0=None, t1=None):
        """First occurrence of `phrase` whose start lies in [t0, t1] → abs sec.
        None when transcript missing or phrase not found in the window."""
        p = "".join(ch for ch in str(phrase) if ch not in self.PUNCT)
        if not p or not self.text:
            return None
        idx = 0
        while True:
            k = self.text.find(p, idx)
            if k < 0:
                return None
            t = self.times[k]
            if (t0 is None or t >= t0) and (t1 is None or t <= t1):
                return t
            idx = k + 1


# ── slot helpers ─────────────────────────────────────────────────────────────
def _norm_slot(v):
    """str | dict → {"id", "atWord"?, "offset"?} ; None → None."""
    if v is None:
        return None
    if isinstance(v, str):
        return {"id": v}
    if isinstance(v, dict) and v.get("id"):
        return v
    return None


def _sel(ctx, spec, children=False):
    base = f'.card[data-card-id="{ctx["cid"]}"] #{spec["id"]}'
    return base + " > *" if children else base


def _t(ctx, rel):
    """Card-relative seconds → quantized absolute."""
    return ctx["q"](ctx["start"] + rel, ctx["fps"])


def _slot_t(ctx, spec, default_rel):
    """Phase start for a slot: atWord (resolved in this card's window, slip
    pre-roll allowed) wins; else the shot's default. Returns (abs_t, note)."""
    if spec and spec.get("atWord"):
        hit = ctx["words"].resolve(spec["atWord"], ctx["start"] - 0.5, ctx["end"])
        if hit is not None:
            off = float(spec.get("offset", 0) or 0)
            t = max(hit + off, ctx["start"] + 0.05)
            return ctx["q"](t, ctx["fps"]), f'word"{spec["atWord"]}"@{hit:.2f}s'
        ctx["warn"](f'{ctx["cid"]} shot slot #{spec["id"]}: atWord "{spec["atWord"]}" '
                    f"not found in this card's window — using the default offset.")
    return _t(ctx, default_rel), None


def _host_on(ctx):
    return [f"    tl.set('.card-host[data-card-id=\"{ctx['cid']}\"]', "
            f"{{ visibility: 'visible', opacity: 1 }}, {ctx['ds']:.4f});"]


def _fade(ctx, spec, t, dur=0.5, y=10):
    return (f"    tl.fromTo('{_sel(ctx, spec)}', {{ opacity: 0, y: {y} }}, "
            f"{{ opacity: 1, y: 0, duration: {dur}, ease: 'power3.out' }}, {t:.4f});")


# ── shot emitters ────────────────────────────────────────────────────────────
def _shot_number_landing(ctx, slots, params):
    """Signature: the number counts up WHILE it grows into place (value-scaled
    landing), then evidence chips push in through the back half."""
    out = _host_on(ctx)
    dd = ctx["dd"]
    num = slots["number"]
    n_sel = _sel(ctx, num)
    frm = params.get("from", 0)
    to = params.get("to", 100)
    fmt = params.get("fmt", "")
    cdur = min(1.5, max(0.9, dd * 0.22))
    if slots.get("kicker"):
        out.append(_fade(ctx, slots["kicker"], _t(ctx, 0.2), 0.45, 8))
    tn, _ = _slot_t(ctx, num, 0.5)
    out.append(f"    tl.fromTo('{n_sel}', {{ opacity: 0, scale: 0.82 }}, "
               f"{{ opacity: 1, scale: 1, duration: {cdur}, ease: 'power2.out' }}, {tn:.4f});")
    out.append(f"    (function(){{const o={{v:{frm}}};tl.to(o,{{v:{to},duration:{cdur},ease:'power2.out',"
               f"onUpdate:function(){{const el=document.querySelector('{n_sel}');"
               f"if(el)el.textContent=__fmt(o.v,'{fmt}');}}}},{tn:.4f});}})();")
    if slots.get("label"):
        out.append(_fade(ctx, slots["label"], ctx["q"](tn + cdur * 0.6, ctx["fps"]), 0.5, 8))
    if slots.get("underline"):
        tu = ctx["q"](tn + cdur + 0.1, ctx["fps"])
        out.append(f"    tl.fromTo('{_sel(ctx, slots['underline'])}', "
                   f"{{ scaleX: 0, transformOrigin: '0% 50%' }}, "
                   f"{{ scaleX: 1, duration: 0.55, ease: 'power3.out' }}, {tu:.4f});")
    if slots.get("detail"):
        td, _ = _slot_t(ctx, slots["detail"], max(dd * 0.55, 0.5 + cdur + 0.5))
        out.append(_fade(ctx, slots["detail"], td, 0.55, 12))
    if slots.get("chips"):
        tc, _ = _slot_t(ctx, slots["chips"], max(dd * 0.5, 0.5 + cdur + 0.3))
        out.append(f"    tl.fromTo('{_sel(ctx, slots['chips'], children=True)}', "
                   f"{{ opacity: 0, xPercent: 22 }}, "
                   f"{{ opacity: 1, xPercent: 0, duration: 0.55, ease: 'power3.out', stagger: 0.35 }}, {tc:.4f});")
    return out


def _shot_list_cascade(ctx, slots, params):
    """Signature: items self-assemble in a stagger spread through the mid/back
    of the card — never dumped at entry (grid-card-assemble, back-loaded)."""
    out = _host_on(ctx)
    dd = ctx["dd"]
    stagger = float(params.get("stagger", 0.35))
    if slots.get("kicker"):
        out.append(_fade(ctx, slots["kicker"], _t(ctx, 0.15), 0.45, 8))
    if slots.get("title"):
        tt, _ = _slot_t(ctx, slots["title"], 0.3)
        out.append(f"    tl.fromTo('{_sel(ctx, slots['title'])}', "
                   f"{{ opacity: 0, y: 24, filter: 'blur(6px)' }}, "
                   f"{{ opacity: 1, y: 0, filter: 'blur(0px)', duration: 0.7, ease: 'power3.out' }}, {tt:.4f});")
    ti, _ = _slot_t(ctx, slots["items"], max(0.9, dd * 0.3))
    out.append(f"    tl.fromTo('{_sel(ctx, slots['items'], children=True)}', "
               f"{{ opacity: 0, y: 26, filter: 'blur(6px)' }}, "
               f"{{ opacity: 1, y: 0, filter: 'blur(0px)', duration: 0.55, "
               f"ease: 'power3.out', stagger: {stagger} }}, {ti:.4f});")
    if slots.get("badge"):
        tb, _ = _slot_t(ctx, slots["badge"], max(dd * 0.72, 0.9 + dd * 0.3 + 1.2))
        out.append(f"    tl.fromTo('{_sel(ctx, slots['badge'])}', "
                   f"{{ opacity: 0, scale: 0.5, filter: 'blur(2px)' }}, "
                   f"{{ opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.5, ease: 'back.out(2)' }}, {tb:.4f});")
    return out


def _shot_quote_hold(ctx, slots, params):
    """Signature: ONE restrained move, then a long dead-still read — the
    sanctioned breather frame (titlecard-reveal). Held read IS the payload."""
    out = _host_on(ctx)
    dd = ctx["dd"]
    tq, _ = _slot_t(ctx, slots["quote"], 0.35)
    out.append(f"    tl.fromTo('{_sel(ctx, slots['quote'])}', "
               f"{{ opacity: 0, y: 18, filter: 'blur(10px)' }}, "
               f"{{ opacity: 1, y: 0, filter: 'blur(0px)', duration: 1.1, ease: 'expo.out' }}, {tq:.4f});")
    if slots.get("attribution"):
        ta, _ = _slot_t(ctx, slots["attribution"], max(dd * 0.6, 1.8))
        out.append(_fade(ctx, slots["attribution"], ta, 0.6, 8))
    return out


def _shot_compare_split(ctx, slots, params):
    """Signature: mirrored book-open tilts from opposite wings, verdict chip
    lands last (comparison-split). Perspective set once at load."""
    out = _host_on(ctx)
    dd = ctx["dd"]
    l_sel = _sel(ctx, slots["left"])
    r_sel = _sel(ctx, slots["right"])
    out.append(f"    (function(){{var el=document.querySelector('{l_sel}');"
               f"if(el&&el.parentElement)el.parentElement.style.perspective='1400px';}})();")
    tl_, _ = _slot_t(ctx, slots["left"], 0.35)
    tr_, _ = _slot_t(ctx, slots["right"], 0.55)
    out.append(f"    tl.fromTo('{l_sel}', {{ opacity: 0, xPercent: -16, rotationY: 16 }}, "
               f"{{ opacity: 1, xPercent: 0, rotationY: 0, duration: 0.75, ease: 'power3.out' }}, {tl_:.4f});")
    out.append(f"    tl.fromTo('{r_sel}', {{ opacity: 0, xPercent: 16, rotationY: -16 }}, "
               f"{{ opacity: 1, xPercent: 0, rotationY: 0, duration: 0.75, ease: 'power3.out' }}, {tr_:.4f});")
    if slots.get("verdict"):
        tv, _ = _slot_t(ctx, slots["verdict"], max(dd * 0.62, 1.8))
        out.append(f"    tl.fromTo('{_sel(ctx, slots['verdict'])}', "
                   f"{{ opacity: 0, scale: 0.5, filter: 'blur(2px)' }}, "
                   f"{{ opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.5, ease: 'back.out(2)' }}, {tv:.4f});")
    return out


def _shot_mechanism_draw(ctx, slots, params):
    """Signature: draw-then-connect — edges stroke-draw first, nodes spring on
    one per beat, label reads in the back half (constellation/flowchart)."""
    out = _host_on(ctx)
    dd = ctx["dd"]
    if slots.get("center"):
        tc, _ = _slot_t(ctx, slots["center"], 0.3)
        out.append(f"    tl.fromTo('{_sel(ctx, slots['center'])}', "
                   f"{{ opacity: 0, scale: 0.6 }}, "
                   f"{{ opacity: 1, scale: 1, duration: 0.5, ease: 'back.out(1.4)' }}, {tc:.4f});")
    te = _t(ctx, float(params.get("edgesAt", 0.7)))
    if slots.get("edges"):
        e_sel = _sel(ctx, slots["edges"])
        out.append(f"    (function(){{var ps=document.querySelectorAll('{e_sel} path');"
                   f"ps.forEach(function(p,i){{var L=p.getTotalLength();"
                   f"tl.set(p,{{strokeDasharray:L,strokeDashoffset:L}},{ctx['ds']:.4f});"
                   f"tl.to(p,{{strokeDashoffset:0,duration:0.6,ease:'power2.inOut'}},{te:.4f}+i*0.22);}});}})();")
    tn, _ = _slot_t(ctx, slots["nodes"], max(dd * 0.3, 1.1))
    out.append(f"    tl.fromTo('{_sel(ctx, slots['nodes'], children=True)}', "
               f"{{ opacity: 0, scale: 0.7, y: 10 }}, "
               f"{{ opacity: 1, scale: 1, y: 0, duration: 0.5, ease: 'power3.out', stagger: 0.28 }}, {tn:.4f});")
    if slots.get("label"):
        tl2, _ = _slot_t(ctx, slots["label"], max(dd * 0.65, 2.2))
        out.append(_fade(ctx, slots["label"], tl2, 0.55, 10))
    return out


def _shot_token_cycle(ctx, slots, params):
    """Signature: a fixed line holds while its variable slot hard-cuts token →
    token → token (kinetic-type sub-shape A); last token holds + accent.
    Tokens are stacked children of #tokens (author CSS stacks them); params.count
    MUST match the DOM child count."""
    out = _host_on(ctx)
    dd = ctx["dd"]
    n = int(params.get("count", 0) or 0)
    if n < 2:
        ctx["warn"](f'{ctx["cid"]} shot token-cycle: params.count missing/{n} — defaulting to 3; '
                    f"set it to the real token child count.")
        n = 3
    cad = float(params.get("cadence", 0) or 0) or min(max(dd * 0.18, 0.7), 1.2)
    tok = slots["tokens"]
    base = _sel(ctx, tok)
    if slots.get("line"):
        out.append(_fade(ctx, slots["line"], _t(ctx, 0.2), 0.6, 14))
    t_first, _ = _slot_t(ctx, tok, 0.6)
    # park all tokens except none; discrete shows/hides at exact frame times
    out.append(f"    tl.set('{base} > *', {{ opacity: 0 }}, {ctx['ds']:.4f});")
    for i in range(n):
        ti = ctx["q"](t_first + i * cad, ctx["fps"])
        out.append(f"    tl.set('{base} > :nth-child({i + 1})', {{ opacity: 1 }}, {ti:.4f});")
        if i > 0:
            out.append(f"    tl.set('{base} > :nth-child({i})', {{ opacity: 0 }}, {ti:.4f});")
    if slots.get("accent"):
        ta = ctx["q"](t_first + (n - 1) * cad + 0.3, ctx["fps"])
        out.append(f"    tl.fromTo('{_sel(ctx, slots['accent'])}', "
                   f"{{ scaleX: 0, transformOrigin: '0% 50%' }}, "
                   f"{{ scaleX: 1, duration: 0.5, ease: 'power3.out' }}, {ta:.4f});")
    return out


def _shot_headline_stack(ctx, slots, params):
    """Signature: statement beats replace each other in place (kinetic-type
    sub-shape B) — each flies in, hard-clears for the next; the LAST beat holds;
    optional payoff pops after. params.count MUST match the DOM child count."""
    out = _host_on(ctx)
    dd = ctx["dd"]
    n = int(params.get("count", 0) or 0)
    if n < 2:
        ctx["warn"](f'{ctx["cid"]} shot headline-stack: params.count missing/{n} — defaulting to 3; '
                    f"set it to the real beat child count.")
        n = 3
    cad = float(params.get("cadence", 0) or 0) or min(max(dd * 0.22, 0.9), 1.6)
    beats = slots["beats"]
    base = _sel(ctx, beats)
    t0, _ = _slot_t(ctx, beats, 0.35)
    for i in range(n):
        ti = ctx["q"](t0 + i * cad, ctx["fps"])
        out.append(f"    tl.fromTo('{base} > :nth-child({i + 1})', "
                   f"{{ opacity: 0, y: 34, filter: 'blur(10px)' }}, "
                   f"{{ opacity: 1, y: 0, filter: 'blur(0px)', duration: 0.45, ease: 'expo.out' }}, {ti:.4f});")
        if i < n - 1:
            tclear = ctx["q"](t0 + (i + 1) * cad - 0.0667, ctx["fps"])
            out.append(f"    tl.set('{base} > :nth-child({i + 1})', {{ opacity: 0 }}, {tclear:.4f});")
    if slots.get("payoff"):
        tp, _ = _slot_t(ctx, slots["payoff"], (t0 - ctx["start"]) + (n - 1) * cad + 0.8)
        out.append(f"    tl.fromTo('{_sel(ctx, slots['payoff'])}', "
                   f"{{ opacity: 0, scale: 0.6, filter: 'blur(4px)' }}, "
                   f"{{ opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.55, ease: 'back.out(1.8)' }}, {tp:.4f});")
    return out


# ── registry + dispatcher ────────────────────────────────────────────────────
SHOTS = {
    "number-landing": (_shot_number_landing, ("number",)),
    "list-cascade": (_shot_list_cascade, ("items",)),
    "quote-hold": (_shot_quote_hold, ("quote",)),
    "compare-split": (_shot_compare_split, ("left", "right")),
    "mechanism-draw": (_shot_mechanism_draw, ("nodes",)),
    "token-cycle": (_shot_token_cycle, ("tokens",)),
    "headline-stack": (_shot_headline_stack, ("beats",)),
}


def emit_shot(shot_cfg, ctx):
    """Expand a card's `shot` config into GSAP timeline lines.
    Returns list[str], or None (with a warn) → caller falls back to the beat
    path so a bad shot never kills the build."""
    key = (shot_cfg or {}).get("key")
    if key not in SHOTS:
        ctx["warn"](f'{ctx["cid"]} shot: unknown key "{key}" — falling back to beat.')
        return None
    emitter, required = SHOTS[key]
    raw_slots = (shot_cfg or {}).get("slots") or {}
    slots = {name: _norm_slot(v) for name, v in raw_slots.items()}
    slots = {name: v for name, v in slots.items() if v}
    missing = [s for s in required if s not in slots]
    if missing:
        ctx["warn"](f'{ctx["cid"]} shot "{key}": missing required slot(s) {missing} '
                    f"— falling back to beat.")
        return None
    params = (shot_cfg or {}).get("params") or {}
    out = [f"    // shot:{key} — see references/card-shots.md"]
    out.extend(emitter(ctx, slots, params))
    return out
