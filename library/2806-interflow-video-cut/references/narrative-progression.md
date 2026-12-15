# Narrative Progression — 叙事递进编排（让卡片像在「讲一个推进的逻辑」）

**What this is.** A way to *arrange a sequence of cards* (and stage the reveals
inside a card) so an explainer / argument 口播 reads as **one building chain**,
not six disconnected islands. The motion **carries the logic** — an input moves,
a breakpoint appears, a result lands — instead of decorating it.

**What this is NOT.** Not a visual style. It borrows the *progression discipline*
(reveal in stages, let motion mean something) and expresses it **entirely in this
skill's own vocabulary** — `beat` / `transition` / `data-anim` / `zone` / theme
palette. Hold every visual token fixed (fonts, `var(--accent-N)`, ornament,
overflow guards). Nothing here changes the look; it changes the *sequencing*.

**When to reach for it (Step 6).** The transcript *argues or explains* — a
mechanism ("how X works / why X breaks"), a cause→effect, a this-vs-that, a
setup→payoff opinion. **Don't** force it on a flat list of independent takeaways
(那种保持平铺，let each card stand alone). One signal: if you can say "first…
which causes… which is why… so…" across the cards, it wants an arc.

---

## The core move: stage the reveal (motion = logic)

A weak card shows everything at frame one. A progression card **builds over its
life** — each element enters when the argument reaches it. You already have the
mechanism: `data-anim-at` times each element's entrance. Use the *timing* to
sequence meaning:

```
kicker (badge-pop  @0.2)  →  claim (lines-reveal @0.6)  →  evidence (digit-flip @1.2)  →  payoff (blur-swap/shimmer @1.8)
   "这里要讲什么"              "主张本身逐行升起"             "数字/证据 flip 进来"            "落点词亮一下"
```

One card, but the viewer's understanding accrues in the same order the speaker
builds it. Still **one primary effect per element + 恰到好处** — staging ≠ stacking
three wiggles on one element. Spring eases (`back.out`) as everywhere else.

---

## Four arcs (pick by what the transcript does)

Each arc is a *card sequence*. Beats/transitions/anims below are defaults — adjust
to content, keep the DNA.

### Arc A — 问题 → 机制 → 产出 (process / mechanism)
For "how it works" / "why it breaks". The chengfeng 7-step, generalized:

| card | role | `beat` | `transition` out | staged reveal (`data-anim`) | accent |
|---|---|---|---|---|---|
| 1 | 起·context（这是什么场景） | `settle` | `page` | host settles, title `lines-reveal` | accent-0 |
| 2 | 输入·起因（something enters） | `kinetic` | slip | the input element flies in (`kinetic-chars`/`blur-in`) | accent-0 |
| 3 | **断点·问题**（here's where it breaks） | `cut` | slip | problem word `blur-swap`, hard punch, **red accent** | accent-2/红 |
| 4 | 机制·方案（how it's handled） | `montage` | `reveal` | steps `lines-reveal` stagger | accent-1 |
| 5 | 产出·结果（the output） | `settle`/`hold` | slip | number `digit-flip` or ✓ `check-draw` | accent-3 |
| 6 | 收·小结（the takeaway） | `hold` | `cut` | 金句 `blur-swap`, 不漂移 | accent-0 |

`page` on card 1→2 reads as "moving along the chain"; `reveal` on 3→4 reads as
"drilling into the fix". Use **red accent only on the 断点 card** — the one place
tension should spike (this is the lesson worth keeping from their 三色 system, in
your palette, not theirs).

### Arc B — 分阶段揭示 (staged single card)
One dense claim with setup→evidence→payoff that deserves to *build in place* rather
than split. `beat: montage` or `kinetic`. Stage as the core move above:
kicker→claim→evidence→payoff on rising `data-anim-at`. Use when splitting would
make each part too thin to be its own card (< ~1.5s).

### Arc C — 对比递进 (comparison build)
this-not-that / 旧vs新. `zone: whiteboard-area` two-column.
- show side A first (`settle`, A column `lines-reveal`),
- B slides in beside it (`icon-swap` or a second `blur-swap` on the B column),
- verdict chip punches in last (`badge-pop`, accent on the winner).
Don't reveal both columns at once — the *sequence* is the point.

### Arc D — 认知翻转 (expectation → break → resolve)
Opinion / hook 口播. Three cards:
- **setup** expectation (`kinetic`, big主张),
- **break** it (`cut` beat, hard punch, red accent, `blur-swap` the reversal word,
  **exit `transition: shatter`** — the old belief physically breaks apart),
- **resolve** into the 金句 (**enter with `word-slam`** on the new claim, then
  stillness = weight).
The shatter + word-slam pair is THE impact moment of a flip film — it consumes
2 of the ≤3 whole-film impact budget (`impact-motion.md`), so a flip film
usually spends the remaining 1 on the opening hook and nothing else. If the
budget is already spent, fall back to the legacy form: `transition: cut`
break→resolve, `blur-swap` on the reversal word.

---

## Storyboard snippet (Arc A, 3 of 6 cards)

```json
{ "id": "card-02", "intent": "输入进入系统", "beat": "kinetic", "transition": "slide",
  "zone": "fullscreen", "accentIndex": 0,
  "contentHints": { "kicker": "第一步", "title": "原始素材进来", "anim": "title:blur-in@0.5" } },
{ "id": "card-03", "intent": "断点——这里卡住了", "beat": "cut", "transition": "reveal",
  "zone": "fullscreen", "accentIndex": 2,
  "contentHints": { "kicker": "问题", "title": "卡在这一步", "anim": "title:blur-swap@0.3" } },
{ "id": "card-04", "intent": "机制如何处理", "beat": "montage", "transition": "slide",
  "zone": "whiteboard-area", "accentIndex": 1,
  "contentHints": { "rows": ["检测","分层","重拼"], "anim": "rows:lines-reveal@0.6 stagger0.12" } }
```

(`anim` in `contentHints` is your note-to-self for Step 8 — when you write the
card HTML you add the real `data-anim-at` / `.line` hooks; `build-timeline.py`
compiles them. The beat drives the whole-card lifecycle in parallel.)

---

## Discipline (so progression never becomes their 小黑 trap)

- **Arc serves the argument, not the reverse.** Their failure mode is making
  *every* video a literal 7-step 物理隐喻 diagram. Only arc when the transcript
  genuinely argues; a takeaways list stays flat (each card independent).
- **Motion means something or it's cut.** An element that moves should move
  *because the logic reached it* (input enters, problem appears). No decorative
  drift-for-drift's-sake — that's the same "ghost arrow" anti-pattern, just yours.
- **One primary effect per element, spring, slip ≈ 0.55s** — all the existing
  restraint from `transitions-dev-motion.md` + `composition-assembly.md` still
  rules. Staging spreads effects across *time*, it doesn't license more of them.
- **Hold the visual DNA fixed.** Red accent on the 断点 card pulls from your theme
  palette (`--accent-2` or the theme's warning hue), never an off-theme hex.
- **Keep the speaker present.** The arc annotates a talking head; opening/closing
  cards keep the face (large PIP / full-bleed) — see Step 6's speaker-presence rule.
```
