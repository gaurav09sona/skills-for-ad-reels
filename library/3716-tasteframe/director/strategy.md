# Content strategy

Do this in the brief phase, before any script or picture. Save the result as `strategy.json` in the job folder (shape: `templates/strategy.json`). The guard does not open phase director without it.

Sections 1 to 4 are numbered because the director phase reads them again (`node scripts/section.mjs director/strategy.md 1 2 3 4`).

This file adds what `director/brief.md`, `director/story.md` and `director/rhythm-cutting.md` do not hold. Those files still own the one message, the energy curve and the cut rules.

## What the evidence is

No evidence here measures retention, saves or shares. Every number is association, not cause. A rule is a default to test, never a promise of views.

Grades: **STRONG** and **WEAK** come from counted clips, top 40 vs bottom 40 by views. **TIP** is practitioner advice, never measured. **SEEN** was observed, with no link to views. **(1)** marks a rule with one sample only. **DATA** comes from large datasets that compare each video with its own account's median: correlation only, and two of them found no technique that predicts views inside one account. So topic and pain are the engine, and the hook rules are a floor: do not fail them.

## The fields

Fill every field for every film, in this order. The pain comes before any hook is written.

1. **Viewer.** One specific person, not everyone. TIP (1). Awareness stage comes from `director/brief.md`.
2. **Pain** (`pain`). The viewer's problem in their own words, one line: the moment that hurts, not the topic the film teaches. DATA: topic outranks technique.
3. **Promise.** One sentence: what the viewer gets if they stay. One idea per film. TIP (1). On a story film the promise is the premise. SEEN (1).
4. **Hook** (`hook.type`, `hook.line`). Rules in "Hook: pain first".
5. **Frame 0** (`frame0`). One lived scene (`where`, `who`, `doing`), the hook text on screen (`text`), and what the picture holds back until the payoff (`withholds`).
6. **Structure.** List, story, or lesson on one object.
7. **Retention beats.** Planned changes that give the viewer something new.
8. **Re-hooks** (`rehooks`). Each new question, with its time. Rules in "Re-hook clock".
9. **Climax.** The one beat that pays the promise.
10. **Ending** (`ending.mode`). `resolve` or `cta`. Set `film` to `product`, `brand`, `showcase` or `reference` first.

## 1. Hook: pain first

1. Write `pain` first, then the hook from it. The hook is the contrast between the viewer's own pain and what they wish were true, left as an open question. It is never a topic title.
2. Line 1 names a situation the viewer has lived. Recognition openers ran 1.18x the account median, instructional ones 0.94x. DATA.
3. No preamble in the first 3 s of voice or text: no greeting (0.81x), credentials (0.90x), "day N", "how to" (0.99x) or "N tips" (0.97x). DATA. The check fails these.
4. Write the hook on screen at frame 0 and also speak it. Written hook 1.79x, spoken only 0.62x. DATA. Text on frame 0 is at full opacity (`director/story.md`). Keep it to 8 words.
5. Frame 0 is a lived scene: a place, a person, an action inside the pain. Never a logo, title card, blank frame, product still life or a grid that is already full. Real place 2.28x, product close-up 0.56x, title card had the worst skip rate. DATA.
6. **Frame 0 teases the conflict. It never shows the payoff state or the finished answer layout.** No total, no result line (a blank one gives the layout away too), no chart with every bar already in place. Show the pieces of the conflict moving in on the beat (7 ticks and 3 crosses snapping in, not the summed chart) and leave the answer absent. Write what is absent in `frame0.withholds`; `where`, `who` and `doing` describe only what is on screen at 0 s. One blind A/B was lost on this alone: hook 6 vs 8, because frame 0 was the finished chart and the reveal at 8 s had nothing left to show. (1). The check fails it in the plan, in storyboard beat 1 and on the rendered film.
7. Give frame 0 a contrast or a surprise: two things to compare (before and after, claim and reality), one huge number with stakes, or a subject the viewer would not predict from the topic.
8. Say "you" ("ถ้าคุณ…"), not "I". Hook VO is 12 words or fewer. WEAK.
9. A number in the hook must be real, sourced, and framed as the gap from what the viewer assumes. A bare digit adds about 5 %; money and percent hooks score below no number, because they read as ads. DATA.
10. Stack levers on the one hook line, as many as stay true: the value the viewer gets, a timeframe, expertise condensed for them, "this is about you", the story left as a question. TIP (1).
11. Each beat after the hook raises the stakes. In the voice, stress the contrast word of each line. Captions run in 1 to 4 word chunks. TIP (1).

## 2. Re-hook clock

1. Give the viewer a new reason to keep watching every 15 to 25 s: a new question, a visible payoff, raised stakes or a change of shot type. Tighter than 15 s interrupts the payoff. Looser than 25 s lets the viewer guess the rest. DATA.
2. Write each one in `rehooks` as `{at, question}`: the question the viewer now has. A film of 30 s or more needs at least 2. A film of 15 to 30 s needs at least 1. No gap from the hook, between re-hooks, or to the end may pass 25 s.
3. Starting clock for 30 s: a viewer question at 0 s, 4-8 s, 12-16 s and 20-24 s. Scale it with the length. Place a re-hook where tension drops, right after a payoff. Do not space them like a metronome.
4. Pay the first open question before 60 % of the runtime, with a visual event (a reveal, a number that lands), never a list item the viewer can skip to. Then open the second question at once. DATA: an open loop alone is weak (1.39x with steps).
5. Every open question names its payoff beat. A question with no payoff is a cheat: cut it.

## 3. Shot variety

Variety of shot beats raw cut rate (varied shots 6.16x, fast cuts alone 3.39x). DATA.

1. Never run 3 beats in a row with the same layout and camera distance. The storyboard gate fails this.
2. Every beat window of 8 s or less has one visible change.
3. Each beat names the one picture that carries its idea. If the carrier is only text, redraw the beat.
4. Change shot type, not only speed: wide to detail, flat to depth, object to scene.
5. Land scene changes on a sound or a word onset (`director/rhythm-cutting.md`).

## Trend step (launch or awareness film)

Run this before the fields for any launch or awareness film.

1. Research live formats in the viewer's niche now. Separate "exists" (a format is seen) from "growing" (more uses over time).
2. Count independent sources. Several agent reports that read the same page are one source.
3. Keep each view count with its date and source. Weak evidence stays weak: do not round it up into a rule.
4. Never promise retention numbers from a trend.
5. Open with the format. Deliver the brand at the climax only if the story earns it. Record any brand-timing exception, with the reason, in the job's brief or `strategy.json`, and cite the brand timing rule in `director/brand.md`.

## Hook types

| Type | Value | Example shape | Evidence |
|---|---|---|---|
| Talk to the viewer | `viewer` | "ถ้าคุณ…", "ใครที่…" | WEAK (1): 10/40 vs 3/40, 2026 only 11/41 vs 3/41 |
| Bold claim | `bold` | One flat statement | WEAK (1): 9/40 vs 4/40, 2026 only 10/41 vs 4/41 |
| Number or named concept | `number` | One real number as a gap from what the viewer assumes, or a named term in line one. Never a tip count | SEEN, several samples. The check adds a WARN |
| Cold open | `cold-open` | A past scene, already mid-action | SEEN (1) |
| Premise | `premise` | "What if…" in one line | SEEN (1) |
| Other | `other` | Contrarian, question, relatable moment | No signal. Allowed, but claim no edge |

- Put hook work before effect work. TIP (1).
- The type is a label. The rules in "Hook: pain first" decide if the hook is good.

## Structure

1. Use both a proof beat and a twist beat. WEAK (1): 24/40 vs 17/40. Neither one alone showed a signal.
2. Do not force a fixed beat order. Only 18 of 101 clips followed the five-beat order (one sample).
3. List items are a sound default for lessons. WEAK (1): 24/40 vs 19/40.
4. A story beat alone earns no claim. It flips in 2026 clips: 15/41 vs 21/41.
5. For a drawn story, use premise, escalation, twist, then cliffhanger. Proposal (1), not measured.

## Length and density

1. Let the content set the length. The brief default of 15 or 30 s is not a target. If a film needs more, tell the user. STRONG (1): median 84.5 s vs 49 s, but r is only 0.20, so length is a marker.
2. A second sample ran 23 to 140 s, and four of seven passed 60 s. SEEN (1).
3. Platform changes this. X top rows ran 8 to 40 s, measured Shorts had a median of 113 s. SEEN (1). Offer both when the user posts on both.
4. Give each beat room. WEAK (1): 5.7 vs 8.6 beats per minute.
5. Eight or more beats is not a goal. It follows from length, confounded).

## Retention beats

Cut count is the wrong measure. The clips show no signal on cuts per 10 s (1.5 vs 1.5). Plan what changes for the viewer.

| Beat | Fits | Evidence |
|---|---|---|
| Staged reveal on one chart or object | Lessons, trading | SEEN (1) |
| Graphic change on a static shot | On-Camera | SEEN (1), about 14 changes in 32 s in one clip |
| Caption change every 2 to 3 s | Drawn stories | SEEN (1) |
| Proof popover at the claim | On-Camera | SEEN (1) |
| Big number that swaps on the beat | On-Camera | SEEN (1) |
| Time, day or age chip | Drawn stories | SEEN (1) |
| Prop card (paper, phone, checklist) | Drawn stories | SEEN (1) |
| Numbered series chip | Series | SEEN, two samples |

Measured pace, for reference only: Thai explainers 31 to 33 cuts per minute, vlog 26, static talking head 4 to 9, 7 clips). Chart clips 1 to 5 (, one creator).

## Climax

1. Name one climax beat in `strategy.json`. It must be the proof or the twist.
2. Write how it pays the promise in one line. If it does not pay, change the beat or the promise.
3. Timing comes from the energy curve in `director/story.md`, and sound comes from `director/sound-voice.md`.

## 4. Ending

Pick one mode in `ending.mode`. Evidence on asks is mixed: one clip set favours an ask (31/40 vs 21/40), larger data puts a "tell me below" ending at 0.61x and a recap ending at 1.52x.

1. **`resolve`** (default; required when `film` is `showcase` or `reference`). The last beat has kind `resolve`. It answers the opening question as a picture, holds at least 1.5 s (`ending.holdSec`), and carries no ask, link, handle or "follow". `ending.line` says what the last picture shows. It may be a line the viewer wants to say about themselves.
2. **`cta`** (product and brand films that need an action). Exactly one `cta` beat, last. One direct ask in `ending.line`, picked from the purpose in the brief. No source shows which ask works.
3. A loop ending only when a second watch shows something new.
4. A series may end on a next-episode card. SEEN (1).

## Faceless: strategy owns everything

We write the script and the voice, so every field shapes the words.

1. Write the script to the fields.
2. Choose narration to "you", or a silent text-led film. SEEN (1). Confirm any silent film with the user.
3. A character is optional. If the film uses one, record its form in `strategy.json`. The three forms are a free choice. Study support covers simple flat characters only.

| Form | Value | Style ids |
|---|---|---|
| Sticker | `sticker` | `mascot-explainer` |
| Paper-cut | `paper-cut` | `editorial-collage` (nearest family; no study measured paper-cut) |
| Mascot | `mascot` | `mascot-explainer`, `presenter-steps` |

Character rules:

1. Keep the shape simple and repeatable. SEEN (1).
2. Keep one character the same across shots and episodes. Proposal (1).
3. Avoid rich facial acting and painterly scenes, because code draws them poorly. (1).
4. Long dialogue needs a set of mouth shapes first. (1).
5. Vary each episode's story and narration. Template-looking series risk YouTube's inauthentic content rule. (1).

## On-Camera: strategy covers the edit only

The user supplies the footage. **Never rewrite, add or put words in what the person said.** The fields shape choices, not words.

1. **Hook.** Search `word-map.json` for a line that names the pain and fits a hook type. Move that whole sentence to the front. A weak opener gets a WARN, not an ERROR, because the words are theirs.
2. **No good line?** Say so and ask for one new take. Do not write a line for them and do not make a voice.
3. **Reorder.** Move whole sentences only. Never join parts so the meaning changes. Show each moved line in the package summary.
4. **Cut.** Remove filler and long pauses. Users call this the slowest job, on weak evidence. SEEN (1). Leave room per beat.
5. **Graphics.** Use the retention beats above. Proof popovers and numbers use only the user's real material.
6. **Ending.** In `cta` mode use the person's own ask if they said one. If they did not, add it as text or an end card, never as voice.
7. **Captions.** Captions show the spoken words. You may fix speech-to-text errors, and Thai-English terms fail most often. SEEN (1). List those fixes for the user to check.

Record every kept range in `edit`, in final order. Spoken `hook.line` and a `cta` mode `ending.line` must be found in the word map. Set `ending.spoken` to false for a text-only ask.

## Trading films

1. Never use profit, payout or return claims, even when top hooks do.
2. Use risk numbers instead, such as "10 losses at 1% vs 5%".
3. Mark example data on screen and add a disclaimer slate.
4. Do not give advice through an AI persona. Finance personas fall in YouTube's demonetised class. (1).
5. Set `domain` to `trading`, so the check runs. Legal review is still open before any pack sale.

## Do not claim

These showed no signal in the counted clips (the larger data in "Hook: pain first" outranks it for recognition hooks): contrarian, question or relatable hooks, one-line hooks, rough words, saying your own name, caption position, cuts per 10 s, sign-off slogans, talking-head format itself.

Never promise views, income or growth in copy.

## Checks

| Rule | Check |
|---|---|
| Every field filled | `scripts/check-strategy.mjs` (Pro), by hand in Free. The guard runs it at phase director, at the package gate and at build |
| Pain is the viewer's words, not a topic, and not the promise | Same |
| Hook type is real, hook comes first, no greeting, credential, how-to or tip list in line 1 | Same |
| Frame 0 is a lived scene with hook text, not a logo, title card or still life | Same |
| Frame 0 holds the answer back: `frame0.withholds` filled; no total, result or finished layout in `frame0`, hook beat line or storyboard beat 1 | Same (reads `storyboard.json` next to the file) |
| The rendered frame 0 is not the picture the payoff builds | `scripts/render-check.sh` frame-0 spoiler (Pro), through `scripts/qa-check.sh`; the guard refuses delivery without its receipt |
| Proof and twist both present | Same. A written `noProofTwistWhy` passes with WARN |
| Climax is the proof or twist | Same |
| First payoff before 60 % of the runtime | Same |
| Re-hooks: count, new questions, no gap over 25 s | Same |
| Ending: `resolve` has no ask and holds 1.5 s; `cta` has one ask, last; showcase and reference resolve | Same |
| Storyboard key frames drawn, no 3 beats alike | `scripts/guard.mjs` at the package gate |
| Beats per minute | Same, report only |
| On-Camera: spoken lines exist in the word map, edit ranges are real | Same |
| Character form is real | Same |
| Trading: no return claims | Same |
| Viewer is specific, climax pays the promise | By eye at the brief summary |
| Moved lines shown to the user | By eye at the package summary |
