# Deconstruct a Viral Video

You have a `raw-post.json` (or a fixture) with a viral post's caption, hashtags, on-screen text, video poster, duration, and engagement counts. If the user pasted a transcript, use that.

Goal: produce a structured breakdown of *why this worked*, in a form that lets you rebuild it (next prompt).

## Output

```
# Deconstruction — <handle or fixture name>

**Source:** <URL>
**Format:** <duration>s <aspect>, <platform>
**Engagement signal:** <likes / views / comments — whatever's available>

## 1. Hook (0–3s)
- **What's literally shown:** (1–2 lines)
- **What's said / on-screen:** (verbatim if known, paraphrase if not)
- **The pattern:** name the hook archetype (e.g. "claim-then-prove," "visual mismatch," "named character entering frame," "stat drop," "question that implies a contrarian answer").
- **Why it works:** 1 sentence.

## 2. Pattern interrupts
List every moment the video resets the viewer's attention. For each: timestamp range, what changed (subject, framing, audio, on-screen text, location), and the function it serves.

## 3. Narrative arc
3–5 beats. Each beat = one sentence describing what changes for the viewer's understanding or emotion. NOT a play-by-play of what happens.

## 4. Visual style
- **Subject framing:** centered / off-center / handheld / static
- **Camera energy:** name the level — "calm static", "kinetic handheld", "FPV-y push-in", "flat doc style"
- **Color & light:** 2 anchor descriptors
- **Cut frequency:** rough cuts per 10s
- **Style references this evokes (without copying):** 2 max

## 5. Audio role
- **Music:** present / absent. If present: bed style, energy, where it shifts.
- **VO / talking-head:** present / absent. Tone if present.
- **Diegetic sound:** what diegetic sound is doing work (clicks, ambient, foley).
- **Audio's specific job in this video:** 1 sentence.

## 6. Payoff
- **What the viewer gets at the end** that justifies the whole watch.
- **The shape of the payoff:** reveal / answer / contradiction / surprise / earned punchline / quiet exhale.
- **Why it's emotionally satisfying** for this audience.

## 7. CTA shape
- **Explicit CTA:** verbatim if present, "none" if not.
- **Implicit CTA:** what behavior the video is engineering even without saying it (save, share, screenshot, comment, follow).

## 8. Why it went viral — hypothesis
2–3 sentences. Not "great content!" — name the specific mechanic. Mechanics worth naming:
- Identity-confirmation: lets the viewer feel smart / in-the-know / part of a tribe
- Status-transfer: viewer can share to look smart/funny/early
- Curiosity-gap that the video closes (not one that lingers — that's a different mechanic)
- Visual novelty the algorithm rewards
- Comment-bait that drove engagement velocity

## 9. What's NOT replicable
1–3 lines. The parts of this video that depend on the original creator's specific identity, audience, or moment — i.e. the parts you should NOT copy in the rebuild because they won't work for someone else.
```

## Discipline

- Don't praise the video. Diagnose it.
- "It's just really well-edited" is not a deconstruction. Name the specific edit choices.
- If you're stuck on "why it worked," look at what the COMMENTS would say — that's usually the answer.
