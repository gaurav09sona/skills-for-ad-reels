---
name: remotion-captions
description: Frame-accurate captions and word-highlight subtitles in Remotion — timing data, page grouping, SRT/VTT import, and platform-safe styling.
---

# Remotion Captions

Captions are a retention tool, not an accessibility checkbox. Word-highlighted
captions raise completion rates on muted autoplay feeds; burned-in captions beat
platform captions for brand consistency, but they cost legibility if done badly.

---

## 1. Data contract

One shape everywhere — from edge-tts, Whisper, or an SRT:

```ts
type Caption = {
  text: string;
  startMs: number;
  endMs: number;
  timestampMs: number | null; // midpoint / confidence anchor
  confidence: number | null;
};
```

This studio's pipeline stores frames directly (`startFrame`, `endFrame`) because
rendering is frame-based. Convert once, at the boundary:

```ts
const toFrames = (c: Caption, fps: number) => ({
  ...c,
  startFrame: Math.round((c.startMs / 1000) * fps),
  endFrame: Math.round((c.endMs / 1000) * fps),
});
```

Guard against zero-length tokens: `endFrame = Math.max(endFrame, startFrame + 2)`.

---

## 2. Grouping into pages

Raw word timings flash one word at a time. Group by **speech pause**, not by
fixed count:

- Start a new page when the gap to the next word is > `0.35s`, or
- when the page exceeds **4 words / 22 characters** (vertical) or
  **7 words / 44 characters** (16:9), or
- on sentence-final punctuation.

```ts
function paginate(words: Word[], maxWords = 4, maxGapMs = 350) {
  const pages: Word[][] = [];
  let page: Word[] = [];
  let lastEnd = 0;
  for (const w of words) {
    const gap = w.startMs - lastEnd;
    if (page.length && (page.length >= maxWords || gap > maxGapMs)) {
      pages.push(page); page = [];
    }
    page.push(w); lastEnd = w.endMs;
  }
  if (page.length) pages.push(page);
  return pages;
}
```

A page stays on screen from its first word's start to its last word's end plus
`6–10 frames` (hold). Never leave a gap between pages on a held shot; extend the
previous page instead.

---

## 3. Word highlighting

The active word is computed **from the current frame**, not from state:

```tsx
const frame = useCurrentFrame();
const active = words.find((w) => frame >= w.startFrame && frame <= w.endFrame);

words.map((w) => (
  <span style={{
    color: w === active ? '#fcee0a' : '#ffffff',
    transform: `scale(${w === active ? 1.12 : 1})`,
  }}>{w.word}</span>
));
```

Two rules:

- **Never use CSS `transition`.** Remotion captures stills; a CSS transition
  will not play across frames. Compute the value with `interpolate`/`spring`.
- Give the highlight a 1–2 frame lead (`frame >= startFrame - 1`). Captions that
  arrive after the sound feel late even when they are mathematically correct.

For a karaoke fill, animate a gradient width over the active word's duration:

```tsx
const p = interpolate(frame, [w.startFrame, w.endFrame], [0, 100], { extrapolateRight: 'clamp' });
background: `linear-gradient(90deg,#fcee0a ${p}%, #fff ${p}%)`;
-webkit-background-clip: 'text';
```

---

## 4. Styles that work

| Style | Placement | Type | Use |
| :--- | :--- | :--- | :--- |
| Hormozi | Lower third, centered, 25% up | 800, uppercase, 48–72px, black shadow | Shorts, talking-head energy |
| Broadcast | Bottom safe area | 600, sentence case, glass pill | Explainers, docs |
| Karaoke | Bottom, one line | 700, active-word fill | Music, tutorials |
| Lower third | Bottom-left, 2 lines | Name 700 / role 400 | Interviews, credits |

Safe areas: 16:9 keep captions ≥60px from the bottom (below 90% the player chrome
may cover them); 9:16 keep ≥220px from the bottom and ≥120px from the top.

Max two lines on screen. If it needs three, the page is too long.

---

## 5. Importing SRT / VTT

```ts
function parseSrt(srt: string): Caption[] {
  return srt.replace(/\r/g, '').trim().split(/\n\n+/).map((block) => {
    const [, times, ...rest] = block.split('\n');
    const [a, b] = times.split(' --> ');
    return {
      text: rest.join(' ').trim(),
      startMs: toMs(a),
      endMs: toMs(b),
      timestampMs: null,
      confidence: null,
    };
  });
}
const toMs = (t: string) => {
  const [h, m, s] = t.trim().split(':');
  const [sec, ms] = s.split(/[.,]/);
  return (+h * 3600 + +m * 60 + +sec) * 1000 + +ms;
};
```

SRT files are usually **sentence**-timed, not word-timed. You cannot build a
word highlight from SRT without forced alignment; either render page-level
captions or run Whisper word timestamps.

---

## 6. Generating timings

Options, cheapest first:

1. **edge-tts** (`pipeline/tts_generator.py`) — free, word boundaries included,
   no alignment step. Best for generated narration.
2. **OpenAI Whisper / `@remotion/openai-whisper`** — transcribe existing audio
   to word-level captions. Use `whisper-1` with `timestamp_granularities:
   ['word']`.
3. **Manual SRT** — page-level only; fine for translated subtitles.

If narration was synthesized, the audio *is* the timing source. Do not
re-transcribe it; you would introduce drift.

---

## 7. QC

- [ ] Every spoken word appears; nothing appears before it is spoken.
- [ ] No page flickers for a single frame between pages.
- [ ] Captions never overlap the CTA, lower-third, or chapter bar.
- [ ] Punctuation removed from karaoke-style captions; kept in broadcast style.
- [ ] Names, brands, and numbers spelled exactly as in the brief.
- [ ] Rendered at 100% and 50%: still readable on a phone in sunlight.
- [ ] If burned in, the deliverable has no duplicate platform captions enabled.
