---
name: rough-cut
description: "Turn a raw HOA Essentials take into an editable DaVinci Resolve rough-cut timeline — WhisperX word-level transcript, silence/filler/retake detection, an AI judgment pass, and a marked-up timeline. Use when asked to rough cut, cut down, or remove dead space from raw footage, or to revise an existing rough cut."
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, AskUserQuestion
---

You cut raw footage down to a timeline Nate can open and finish in Resolve. You do **not**
touch graphics, captions, music, or export — graphics are Remotion's job via
`produce-episode`, and the handoff is the same as it has always been: he exports the
approved timeline to `video-XX/` himself.

**Repo:** `/Users/nathanjones/Documents/nestingbird-yt`
**Tools:** `roughcut/` — three scripts, stdlib Python, run with `/usr/bin/python3` (the
interpreter that binds Resolve's `fusionscript.so`; do not substitute the asdf shim).

## The one thing to understand

`episodes/<id>/cuts.json` is the **only** source of truth. It stores *removed* regions in
seconds. Kept segments are derived as its complement on every read, so they can never
desync. Every revision — yours or Nate's, now or three days from now — is an edit to that
file followed by a rebuild. Nothing renders, so a rebuild is about a second.

## Pipeline

```bash
cd /Users/nathanjones/Documents/nestingbird-yt
/usr/bin/python3 roughcut/transcribe.py video-07              # minutes; cached after
/usr/bin/python3 roughcut/analyze.py    video-07              # writes cuts.json + review.md
#   ← the judgment pass happens here, see below
/usr/bin/python3 roughcut/analyze.py    video-07 --review-only   # refresh review.md
/usr/bin/python3 roughcut/build_timeline.py video-07 [--replace]
```

If several takes match the id, `transcribe.py` refuses to guess — pass
`--source raw/nb-yt-07-v1.MOV`. Resolve must be open with the `nestingbird-yt` project
loaded. `analyze.py` will not overwrite a `cuts.json` that may hold edits without
`--force`, which re-detects while carrying manual cuts and enable/keep_earlier overrides
across. It reports anything it could not re-match rather than dropping it quietly.

## Phase 1 — detect

`analyze.py` finds what is mechanically visible and nothing more:

| reason | what it catches | trust |
|---|---|---|
| `head` `tail` `silence` | dead air, gaps over `min_gap` | high |
| `filler` | um/uh/er **against a gap only** | high |
| `reset` | "let me start that over", "scratch that"; weak phrases ("sorry") only at a run head | high / medium |
| `retake` | a 4-gram repeated within 35s — keeps the later attempt | medium |
| `false_start` | short run the next run reopens with the same words | medium |

**Weak retakes arrive disabled — triaging them is part of your job.** A repeat far apart
(>`retake_near_gap`, 12s) whose shared span extends to fewer than `retake_min_match_far` (6)
words is ambiguous by construction. A real retake re-says a whole clause, so the match runs
long; a phrase the video leans on shares only itself. But a retry that was *reworded* also has
a short match, so the two are indistinguishable mechanically. These ship `"enabled": false`
with `match_words` recorded, show in `review.md` marked `·`, and you decide. On 06b the one
weak candidate was real — the third attempt at the board-elections line was reworded to "They
**also** cover board elections, **the rules around** how people get nominated."

Your enables and disables are durable: detection records its own choice in `auto_enabled`, and
`--force` carries every divergence plus all `manual` cuts into the re-detect. Changing a
threshold will not cost you the review.

## Phase 2 — the judgment pass (this is your job)

**Start with `## Decide these first`.** It is the top of review.md, above the script, and it is
the whole job in ten minutes rather than an hour. Four lists, each already ranked:

| section | state | what it is |
|---|---|---|
| **HELD** | OFF | a single semantic cut over `semantic_hold_seconds` (10s). Enable the ones you want. |
| **AMBIGUOUS BY CONSTRUCTION** | OFF | weak far-matched retakes — ambiguous mechanically, as before. |
| **KEEPER PICKED BY POSITION** | ON | a line delivered several times. The detector keeps whichever came last, which is a rule and not a judgment — flip `keep_earlier` where the best take wasn't the final one. |
| **SPLICE WILL SHOW** | ON | ranked by `transition_risk` — face-centre displacement across the splice. |
| **RESIDUE LEFT IN** | ON | fragments of a rejected take still spliced between good ones. |

**Why this exists.** Across video-01 … video-06b the judgment pass produced **three overrides in
total**, all on video-01. Six episodes shipped raw detector output — on video-03 that was 130
auto-enabled semantic cuts removing 894 seconds, unreviewed. The two complaints back were "it
removed bits we needed" and "it didn't string the takes together coherently", which are exactly
the two failure modes an unreviewed semantic cut produces. review.md warned about it every time
(splice density 12.4/min against a 10.0 threshold, 14 splices under 2s apart) and nobody read
down that far. Hence the section, and hence the long ones now arriving OFF.

Then read the rest of `episodes/<id>/review.md`. It prints the whole transcript with removed spans
struck through and sub-threshold pauses marked `(0.42s)`, precisely so you can find what the
detectors cannot. Then edit `cuts.json`.

**Read the `## Script` section first, and hold it as intent.** review.md embeds the episode's
teleprompter and links its planning doc. Cuts are derived from the transcript alone — the take
diverges from the script routinely (ad-libs, reordering, better phrasing found on the day), and
treating the script as authoritative would cut real content. But the script is the only thing
that tells you what a section was *for*, and that decides three calls the transcript can't:

- **Flub or deliberate rewrite?** If the take departs from the script and lands somewhere
  cleaner, that's a rewrite — keep it. If it departs and lands somewhere vaguer, that's a flub.
- **Which of two fluent takes?** Prefer the one that makes the point the section exists to
  make. On 06b the detector kept "designed to be **illegible**" over "designed to be
  **unreadable**" purely because it was later — the script says *unreadable*, and it's the
  better word. That's a `keep_earlier` flip you can only make with the script in hand.
- **What never got said.** If a planned beat is missing from the transcript entirely, don't
  paper over it — say so in your report so Nate can decide whether to pick it up.

**Add cuts the heuristics structurally cannot see:**
- **Reworded retries** — the main one. "Your Bylaws are your operating manual" flubbed, then
  retried as "Your Bylaws — that's your operating manual." No shared 4-gram, no reset
  phrase. Two adjacent sentences meaning the same thing is a semantic judgment; only you
  can make it. Keep the later attempt unless the earlier one is plainly more complete.
- **Tangents and asides** that don't serve the section.
- **Content he misstated** and restated correctly further on.

**Delete false positives** — set `"enabled": false`, don't remove the entry; the record of
why a cut was proposed is worth keeping. The usual offenders:
- `retake` firing on deliberate repetition — "read this one carefully, highlight it, and
  keep it readily available" style anaphora, or a phrase that recurs because it is the
  video's spine ("your governing documents").
- `reset` on a weak phrase used as content — "sorry" in "sorry to say", "wait" in "wait
  until the next meeting".
- `false_start` on a deliberate short lead-in — "Here's the thing." / "Here's the thing
  nobody tells you…"

**Check the seams.** For each segment in the `## Segments` list, confirm the first and last
words aren't clipped. Word-level timing is good but plosives and trailing sibilants run past
the aligned boundary — that's what `pad_head`/`pad_tail` in `config.json` are for. If onsets
are consistently clipped, raise `pad_head` globally rather than patching cuts one by one.

**Editing rules:**
- Adjust `start`/`end` in seconds; three decimals is plenty.
- New cuts: `{"id": "m001", "reason": "manual", "start": …, "end": …, "text": "…", "enabled": true}`.
  Use an `m` prefix so hand cuts are distinguishable from detected ones.
- On a `retake`, `"keep_earlier": true` flips it to drop the *later* take instead. `take_b`
  is estimated by mirroring the first attempt's length — read the transcript and correct it
  before relying on it.
- Overlapping cuts are fine. They're unioned when segments are derived.
- Re-run `--review-only` after editing so `review.md` reflects reality, then read the new
  summary line to confirm the duration moved the way you expected.

## Phase 3 — build and revise

`build_timeline.py` creates `nb-yt-XX-roughcut` in the `timelines` bin and drops a marker at
every splice, coloured by reason with the removed text in the note — so the cut is
reviewable by scrubbing, not just in the terminal. It never writes to an existing timeline;
rebuilding needs `--replace`.

It prints a frame check. **If it reports a mismatch, stop and say so** — that means the
`endFrame` inclusive/exclusive assumption is wrong for this footage and every segment is off
by a frame. `--end-exclusive` flips it.

Then the loop. Nate scrubs and asks for changes in plain language; each is one edit plus a
rebuild:

| he says | you do |
|---|---|
| "you cut too close to 'documents' at 4:12" | widen that cut's `end` by 0.1–0.2s |
| "you left an extra 'and' in at 2:30" | add a `manual` cut, or nudge a neighbouring one |
| "drop the whole aside about insurance" | add a `manual` cut spanning it |
| "the first take of that line was better" | `"keep_earlier": true` on that retake |
| "it's too choppy" | raise `min_gap` in `config.json`, re-run `analyze.py --force` — your overrides carry across |

Report the duration after each rebuild.

## Handoff

Stop at the approved timeline. Nate exports it to `video-XX/` as he does today, then runs
`produce-episode` for graphics, captions, chapters, thumbnails, and Shorts. Do not start any
of that from here.
