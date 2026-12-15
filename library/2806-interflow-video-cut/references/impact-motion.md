# Impact Motion Kit（炸裂族）— hard-arrival effects + transitions

Ported from the HyperFrames "terminal types → shatters → kinetic word-slam"
reference brief into this skill's `data-anim` / `transition` vocabulary.
**Read this when a film needs real impact moments** — a hook that slams, a
concept that shatters, a command that types itself. The existing kit is silky
(settle / blur / slip); this kit is **hard**: stepped appearance, scale 3→1
deceleration, 2-frame flashes, seeded debris. Impact comes from **timing and
scale, never saturation** — effects inherit **the card's own color tokens**
(visual-effects styles paint from the theme `--accent-N`; 歸藏 clean cards from
their own preset `--accent` — the kit clones/transforms existing card content,
so it never introduces color of its own). Flashes are warm white `#FFF4E6` on
dark themes, auto-switched to ink `#1A1814` on light themes. 炸裂，但克制。

## SLAM DNA（三条铁律 — 全部动效共享，不只这个 kit）

1. **入场硬减速** — `power4.out` / `expo.out`，0.28–0.42s。前 20% 时间走完
   ~60% 位移，符合真实物体撞击的能量释放；永不匀速、永不对称缓动。
2. **落定即静止** — 关键信息落地后 ≥1.5s 完全静止（落定帧后 6 帧内残余运动
   归零）。落定后的**绝对静止**是重音成立的前提——一直漂的字没有"砸"感。
3. **一次一个主角** — 同一时刻只有一个元素做主动作；词间/元素间间隔踩
   0.3–0.45s 节拍（≈88–100 BPM，口播的自然重音节奏）。

scale 3→1 之所以炸：读作"从观众脸上砸向画面"的 Z 轴侵略 + blur 14→0 同时
模拟运动模糊与对焦。完整的 slam 巨字只给重音（≤3 预算）——DNA 全局，SLAM 稀缺。

**Live demo:** [`impact-motion/playground.html`](impact-motion/playground.html)
(open in a browser; `?seek=<sec>` freezes every demo at that time — the same
sampling the renderer does). All statements there are emitted verbatim by
`build-timeline.py`.

## New `data-anim` kinds (element-level)

| kind | feel | required card HTML | key params (defaults) |
|---|---|---|---|
| `type-on` | terminal typing: chars appear **instantly** one-by-one (no fade), caret advances in steps then blinks | `<span class="char">` runs; optional `<span class="caret">` as **last child** (block cursor, CSS-sized); monospace font | `at`, `stagger` (0.055) |
| `char-scramble` | glyphs cycle a deterministic pool, lock left→right | plain text element; optional `data-final="目标文字"` (defaults to own text) | `at`, `duration` (1.1) |
| `word-slam` | per-word slam: scale 3→1 `power4.out`, no bounce | `<span class="word">` children | `at`, `stagger` (0.34), `duration` (0.34) |
| `shake` | impact shake — FIXED keyframes, deterministic | none (put on the landing element or card root) | `at`, `amp` (1, keep ≤1.5) |
| `light-sweep` | one specular band sweeps across (glass sheen) | a `.sweep` overlay child (CSS below) | `at`, `duration` (0.9) |
| `stamp` | rubber-stamp: rotated slam + press-in settle, lands at −2° | none (chips / seals / verdicts) | `at` |
| `mask-lines` (v2) | per-line masked rise (杂志感入场) | `<span class="mask-line">` (overflow:hidden) wrapping `<span class="inner">`; card CSS parks `.inner{transform:translateY(110%)}`, line-height with descender/CJK headroom; no blur (masked anyway) | `at`, `duration` (0.7), `stagger` (0.09) |
| `magnetic-assemble` (v2) | chars fly in from deterministic scatter (golden-angle by index) and converge — slam 的反向，聚合/结论语义 | `<span class="char">` children with `display:inline-block`; ≤30 chars | `at`, `duration` (0.55), `stagger` (0.03) |
| `ink-bleed` (v2) | clip-path circle grows from a point (纸面显影) | card CSS parks `clip-path:circle(0% at X% Y%)` with the SAME X/Y as the params | `at`, `duration` (0.7), `origin-x` (32), `origin-y` (38) |
| `rgb-split` (v2) | 3-frame RGB-split glitch on the WHOLE card (two tinted clone layers) | none — but **dark text/flat-color cards only**; photos tint wrong | `at` |
| `split-flap` (v2) | airport flap-board: scaleY collapse/expand ×2, glyphs swap at the dips | `<span class="char">` with `display:inline-block; transform-origin:50% 0; min-width:1em`; **monospace or CJK only** (uniform widths); ≤14 chars; don't combine with `shatter` on the same card | `at`, `duration` (0.5), `stagger` (0.06) |
| `flip-3d` (v2) | 90°-swap card flip (前→后对比换面) | `.face-front` + `.face-back` children stacked (absolute, inset 0); card CSS parks `.face-back{visibility:hidden}`. **preserve-3d is BANNED** — inline `filter:blur(0px)` left by enter gestures flattens 3D descendants and silently breaks two-face flips; the 90°-swap form survives | `at` |

### v2 storyboard-level hooks

- **`videoPunch`** (per-card field, number or list of numbers = seconds relative
  to card start): `#video-wrap` does an editor-style hard push — scale 1→1.06
  (0.14s `power4.out`) → back to 1 (0.3s). Put it on the speaker's emphasis
  syllable. Scale-only, coexists with `videoBounds` reframes; keep ≥0.5s between
  punches (the generator warns).
- **`beat: "slam"`**: the whole card's children slam in one by one (scale 2.6→1,
  `power4.out`, stagger 0.3) then hold DEAD STILL — the beat-level word-slam for
  hook cards. Needs the card ≥2.5s (generator warns); best in fullscreen /
  whiteboard zones (children overshoot the host during entry, clipped by `.clip`).
  Counts toward the impact budget.

### Authoring gotchas (each one is a shipped bug if missed)

- **Spaces in `.char` runs must be `&nbsp;`** — a literal space inside its own
  `<span>` collapses to zero width and the typed text reads as one word.
- **`type-on` wants monospace** — the caret advances in equal `steps(n)`; with a
  proportional font it drifts off the typing head.
- **`light-sweep` needs the band painted in the card:**

  ```css
  #panel .sweep { position:absolute; top:-30%; bottom:-30%; left:0; width:42%;
    background:linear-gradient(100deg,transparent 0%,rgba(255,244,230,.13) 45%,
      rgba(255,244,230,.20) 50%,rgba(255,244,230,.13) 55%,transparent 100%);
    transform:skewX(-16deg) translateX(-180%); pointer-events:none; }
  ```

  (parent needs `overflow:hidden`; the CSS `translateX(-180%)` parks it off-left
  until the tween runs.)
- **`char-scramble` rewrites the element's text** — keep it a leaf node (no
  child spans), and size the box for the FINAL text (`data-final`).
- **`word-slam` pairs with ONE `shake`** on the container at the last word's
  landing (`at` ≈ slam `at` + (n−1)×stagger) — not a shake per word.
- **`light-sweep` on LIGHT/paper styles**: the warm-white band is invisible on
  paper — swap the gradient stops for an ink/accent sheen at low opacity, e.g.
  `rgba(26,24,20,.10)` peaks (or `color-mix(in srgb, var(--accent) 14%, transparent)`),
  same geometry. Dark styles keep the `#FFF4E6`-family band.
- **`split-flap` initial state**: the element shows its first flap glyph (not the
  final text) from load until `at` — place it so the pre-reveal state reads as
  intentional (a board waiting to flip).

## Style × impact 准入矩阵（哪些效果在哪些风格是默认/慎用）

The kit is composition-level (build-timeline.py injects everything; cards carry
only `data-anim` attributes) — so it is **structurally legal in every style,
including the 歸藏 clean family** (their no-`<script>`/no-`<canvas>`/preset-hex
rules are untouched; `validate-clean-card.mjs` stays green). What varies is
**tonal fit**:

| style family | 默认可用 | 慎用（仅情绪峰值） | 说明 |
|---|---|---|---|
| 炸裂族 (neon-grid-hud / liquid-aurora / holo-iridescent / cinematic-bloom / depth-parallax) | 全部 | — | 本命家族；rgb-split 只在这里最对味 |
| kinetic-megatype（纸面炸裂） | word-slam / slam beat / stamp / flash-cut(墨) / shake | shatter | 巨字风格 = slam 天然主场 |
| glass / glass-hud / spatial / nebula-glass | type-on / word-slam / light-sweep / stamp / punch / flash-cut / flip-3d / mask-lines | shatter / rgb-split | 玻璃质感优先 light-sweep；rgb-split 限纯文字卡 |
| terminal | type-on / char-scramble / split-flap / rgb-split / flash-cut | word-slam | 等宽字家族 = 打字/翻牌/解码主场 |
| swiss / minimal（歸藏 Swiss 支柱） | stamp / flash-cut(墨) / mask-lines / ink-bleed / punch | word-slam / slam beat / shatter | 纪律家族：`scale-pop` 级弹跳只留单一焦点，slam 仅认知翻转峰值 |
| editorial-print / pastel-aura（歸藏 Editorial 支柱） | ink-bleed / mask-lines / stamp / flash-cut(墨) | shatter / rgb-split | 纸面显影 ink-bleed 是这两家的本命入场 |

Freeze-echo（视频冻帧残影）**不在本 kit**：视频帧被引擎按 composition 时间全局
seek，无法确定性冻帧。候选池方案 = pipeline 层 `ffmpeg -ss <t> -frames:v 1` 抽帧
成 `<img>`，叠 2–3 层染色错位残影 + `#video-wrap` filter 脉冲——需要新构建步骤，
等有真实需求再立项。

## 冲击自动分配（Step 6 storyboard 时执行 — pipeline 全自动）

Drafting the storyboard, scan the corrected transcript for these signals and
auto-assign impact — the user never hand-picks:

| transcript 信号 | 分配 | 优先级 |
|---|---|---|
| 认知翻转（"但其实 / 真相是 / 大家都错了"—— setup 被推翻） | break 卡 `transition: shatter` + 下一张 `word-slam` 立新观点 | 1（最高） |
| 开场 hook / 全片最强主张 | `beat: "slam"`（或 `word-slam` + 一次 `shake`） | 2 |
| 情绪爆点 / 章节硬切 / 说话人拍桌瞬间 | `flash-cut` 或 `punch` 转场 + 可选 `videoPunch` | 3 |
| 命令 / 代码 / 工具名展示 | `type-on`（终端面板） | 4 |

**预算硬约束：整片 impact 族（shatter / flash-cut / punch / shake / word-slam /
slam beat）合计 ≤3 次** — 信号多于 3 个时按优先级取最强 3 个，其余全部回落
transitions.dev 丝滑 kit（`blur-swap` / `lines-reveal` / `badge-pop`…）。
`build-timeline.py` 超预算会 WARN。`videoPunch` 不计入预算（作用在视频窗、
不与卡片动效争眼球），但一片 ≤2 次为宜。

## New `transition` values (card exits)

| transition | feel | timing it eats | pair with |
|---|---|---|---|
| `shatter` | card breaks into ~40 seeded triangle shards, flies out with gravity + blur | last **~1s** of the card — needs `endSec−startSec ≥ 1.6s` | 打破旧认知 → next card `word-slam`s the new claim |
| `blinds` | 7 vertical strips slide down, staggered | last ~0.85s | list/chapter done, turn the page |
| `flash-cut` | 2-frame warm flash then hard boundary (anime impact frame) | last ~0.15s; **next card's `startSec` = this `endSec`** (hard contract, like `cut`) | 情绪爆点 / 章节硬切 |
| `punch` | zoom INTO the card + defocus (camera punch) | last ~0.42s | chapter shift with momentum |

Mechanics: `build-timeline.py` emits the `__ik*` helpers once, builds shard/strip
clones **at load time** from a per-card seeded PRNG (`composition.seed + index·31 + 7`)
— the DOM is static before playback, so every seek reproduces exactly. Clones
force `.char/.word/.line/.digit/.caret` children to their **landed** state
(they're CSS-hidden until their tween runs, and tweens only bind the originals —
without this a card that typed its text would shatter into blank shards).

## Content → effect defaults (extends the transitions.dev table)

| the card's content is… | reach for |
|---|---|
| a command / code / terminal output | `type-on` (in a terminal-chrome panel) |
| a technical term / data with suspense | `char-scramble` |
| the hook / 宣言 / 金句巨字 | `word-slam` + one `shake` |
| 打破旧认知 → 立新观点 | `shatter` out, next card slams in |
| 情绪爆点 / chapter hard-shift | `flash-cut` or `punch` |
| a list finished, turning the page | `blinds` |
| a glass card that needs one touch of luxury | `light-sweep` (1–2 per film) |
| a verdict / certification / 达成 | `stamp` |
| the speaker's emphasis syllable | `videoPunch` (storyboard field) |
| a hook card slamming in as a whole | `beat: "slam"` |
| a big title deserving a magazine entrance | `mask-lines` |
| 聚合 / 收束 / "these add up to" | `magnetic-assemble` |
| a paper-style panel developing into view | `ink-bleed` |
| a digital-glitch accent (dark text cards) | `rgb-split` |
| a mechanical reveal (等宽/CJK) | `split-flap` |
| a before→after face swap | `flip-3d` |

## Restraint policy（恰到好处 — this kit amplifies it, not repeals it）

- **One primary impact moment per card**, same as the transitions.dev rule.
- **Whole-film budget: ≤3 impact-family uses** (`shatter` / `flash-cut` /
  `punch` / `shake` / `word-slam` / `slam` beat) — spend them on the real
  emotional peaks; the generator warns past 3. A film that shatters every card
  doesn't 炸, it 吵. `videoPunch` sits outside the budget (it lives on the video
  window) but keep it ≤2 per film.
- The silky kit (settle/slip/drift) stays the **default surface**; impact kinds
  are accents on top of it. **SLAM DNA applies to everything** (hard
  deceleration in, dead-still after landing, one actor at a time) — the DNA is
  global, the full slam is scarce.
- Flash color: warm `#FFF4E6` on dark themes, ink `#1A1814` on light themes
  (auto from `composition.themeId`; override with `composition.flashColor`).
  Debris/blur never exceeds the card's window (hosts are `.clip`); everything
  animates transform/filter/opacity/clip-path only — the overflow contract is
  untouched.
- Clone landed-state rules (`__ikLand`) cover `.char/.word/.line/.digit/.caret`
  opacity, `.mask-line > .inner` transforms and `ink-bleed` clip-paths — if you
  invent a new parked-state pattern, extend `__ikLand` or shatter/blinds clones
  will show the wrong state.
