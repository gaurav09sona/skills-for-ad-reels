# A/B Testing for Shopping Shorts — Reference

## Single-variable principle

For a clean A/B test, change only ONE element between two videos. Anything else equal:
- Same length (±0.5s)
- Same audio voice and same body narration
- Same posting time, day, hashtags, thumbnail strategy
- Same channel and audience

If you change two things at once (hook AND visuals AND CTA), you cannot attribute the result to any single change.

## Variables worth testing (priority order)

| # | Variable | Effort | Learning value | Why |
|---|----------|-------:|---------------:|-----|
| 1 | Hook text (first 3s) | Low | ★★★★★ | First 3s decide retention >70% |
| 2 | Hook visual style (POV, person vs product) | Mid | ★★★★ | Visual breaking pattern is the actual driver |
| 3 | Comment-bait line | Low | ★★★★ | Comments are a direct algorithm signal |
| 4 | Real-name review quote (specific vs abstract) | Low | ★★★ | Save rate impact |
| 5 | Soft CTA mid-video | Low | ★★ | Click-through |
| 6 | Pace (atempo) | Low | ★★ | Retention curve shape |

## Build pattern (shared body, alternate hooks)

```
work_dir/
  audio/
    01-hook.mp3     ← UNIQUE per variant
    02-body1.mp3    ← shared
    02-body2.mp3    ← shared
    03-cta.mp3      ← shared
  video/
    01-hook.mp4     ← UNIQUE per variant
    02-body1.mp4    ← shared
    02-body2.mp4    ← shared
    03-cta.mp4      ← shared
  subs.ass          ← UNIQUE per variant (timing may differ slightly)
```

Generate shared body assets **once**, then build N final variants by swapping in different hook clips.

## KPIs and decision criteria

| KPI | What to look at | Winner threshold |
|-----|----------------|------------------|
| APV (avg view %) | YouTube Studio: 평균 시청 비율 | +5%p over control |
| First-3s retention | Watch-time graph | +5%p in 0–3s zone |
| Comment rate | Comments / views | 1.5× control |
| Save rate | Saves / views | 1.25× control |
| Link CTR | Profile link clicks / views | 1.3× control |
| Like rate | Likes / views | 1.3× control |

## Sample-size minimum

Don't decide before:
- **5,000+ impressions per variant**
- **7+ days of exposure**
- **Same time-window for both variants**

For low-traffic channels, increase to 14 days.

## When to test

- After every viral spike (test what made it work)
- When a new product line launches (re-validate hook style)
- Quarterly hook style refresh

## Documentation template

For each A/B run, capture in a notes file:

```markdown
# A/B Test — [Topic] — [Date]

## Hypothesis
"Changing X will improve [KPI] by [delta] because [reason]"

## Variants
- A (control): [hook text + visual concept]
- B (variant): [hook text + visual concept]
- Single variable changed: [description]

## Production
- A file: <path>
- B file: <path>
- Credits used: <n>
- Shared assets: body1/body2/cta

## Results (after 7 days)
| KPI | A | B | Delta |
|-----|--:|--:|------:|
| APV | | | |
| 3s retention | | | |
| Comment rate | | | |
| Link CTR | | | |

## Decision
- Winner: A or B
- Confidence: high/medium/low
- Action: apply to next N videos / discard / retest with bigger sample
```
