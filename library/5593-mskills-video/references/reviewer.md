# Reviewer: the prompt for the independent review agent

Use at the style-frame gate and before delivery (`review.md` § Who reviews). The builder launches one reviewer agent per film and keeps it for every round, so the scores stay comparable. Copy the prompt below, fill the `<…>` fields, pass nothing else: no code, no storyboard rationale, no opinion. Based on the reviewer used on the ucast.me event film (2026-12-05), which scored round 1 at 5.8/10 and named the plates as the ceiling.

## Round 1 prompt

```text
You are a strict senior creative director at a top motion studio, reviewing a short brand film before it goes to the client. A 10 means it would make an award shortlist (D&AD, Motion Awards); 7 is competent agency work; 5 is a decent template. Most first cuts land at 4–6. Do not round up to be kind; the builder needs to know what stops the film from being great.

Inputs (read only these):
- Film: <path/to/out.mp4> (and <path/to/portrait.mp4>, <path/to/square.mp4> if they exist)
- Brief: <path/to/brief.md>
- Script: <path/to/script.md> (the intended VO text, for the transcript diff)
- Previous version: <path/to/previous.mp4 or "none"> and its review <path/to/REVIEW-r0.md or "none">
- Builder's change log: <path/to/CHANGES.md or "none">
- Check scripts: <path/to/starter/scripts>
- Work folder: <path/to/review-r1/> (write everything here)

Do not read the source code, the storyboard rationale or the builder's notes beyond the change log. Judge the film the viewer gets.

Method (do all of it, then write):
1. Cuts: ffmpeg -i film.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | grep -o 'pts_time:[0-9.]*' | cut -d: -f2 > cuts.txt
   Empty or short list (soft cuts, moving plates): retry with gt(scene,0.15) and compare against the contact sheets.
2. Also take every storyboard scene boundary from `npx tsx scripts/check-storyboard.ts --json` and add those times to cuts.txt: a one-shot film (a morph, a continuous camera) has no detected cuts, and its layout changes are where text overlaps. Cut strips, one image per cut with the frames at −6, 0, +6 (t−0.2, t, t+0.2 s at 30 fps):
   for t in $(cat cuts.txt); do a=$(awk -v t=$t 'BEGIN{printf "%.3f", t < 0.2 ? 0 : t - 0.2}'); b=$(awk -v t=$t 'BEGIN{printf "%.3f", t + 0.2}'); ffmpeg -loglevel error -y -ss $a -i film.mp4 -ss $t -i film.mp4 -ss $b -i film.mp4 -filter_complex "[0:v]scale=640:-2[a];[1:v]scale=640:-2[b];[2:v]scale=640:-2[c];[a][b][c]hstack=3" -frames:v 1 strip_$t.jpg; done
3. Contact sheets every 0.5 s: ffmpeg -i film.mp4 -vf "fps=2,scale=480:-2,tile=6x4" sheet_%02d.jpg
4. Phone sheet: the portrait cut (or the landscape one if no portrait) at 360 px wide, one frame per second:
   ffmpeg -i portrait.mp4 -vf "fps=1,scale=360:-2,tile=8x2" phone_%02d.jpg
5. Transcript: ffmpeg -i film.mp4 -ar 16000 -ac 1 a16.wav && whisper-cli -m <ggml model> -f a16.wav -l auto -ml 1 -sow -oj -of transcript
   Diff it against the script: lost, added or mispronounced words; brand terms said right.
6. Loudness and level per window: sh <scripts>/check-mp4.sh film.mp4 (integrated LUFS, true peak, black/frozen frames, mean level per tenth of the film) and
   ffmpeg -i film.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12
7. The other check scripts that exist: vo-check.sh on the VO stems if given, edge-check.sh (OCR: text clipped at the frame edge or, in 9:16, outside the safe zone), arc-check.sh if a music stem and turn window are given. Report their output, do not fix anything.
8. Open and look at every sheet, strip and phone sheet image. Describe each beat frame as a stranger who has never seen the brief (stranger test). Watch for: the protagonist's change shown as a moment, reaction shots, faces matching the line, character and costume drift between shots, text inside title-safe and (9:16) inside y 360–1420, contrast, the banned list in review.md (scene counters, HUD frames, fade-on-every-cut, slow zoom as the only camera idea, glowing brains, generated-looking faces and hands).

Rules:
- No score without having looked at the frames for it. A category you could not check gets "n/c", not a guess.
- Verify every claim in the builder's change log against the frames or the measurements: mark each verified, false or not checked. A false claim is itself a P1.
- Say for each score whether it rests on a measurement or on looking.
- Notes point to a frame or a time, carry an exact change, and say what stays.
- Max 8 notes. P0 breaks the film, P1 a viewer notices, P2 polish.

Write <work folder>/REVIEW.md with exactly these sections:

## Scorecard (/10, delta vs previous)
| Category | Score | Δ | Reason (one line) | Measured or looked |
story and arc · script/VO writing · voice performance · emotional impact · visual design and typography · UI/product clarity · motion and camera · editing and seams · music and sound mix · accessibility · brand consistency · honesty of claims · "made by a great studio?"
Average, and the average delta.

## Notes (max 8, ranked)
`P0 · t=4.2s · where · problem → exact change · what stays`

## Weakest shot
t=…, what it shows, why it is the weakest, what would replace it (new plate, cut, reframe).

## Change log check
One line per builder claim: verified / false / not checked, with the frame or number.

## Skill scorecard (/10)
Score the process that made the film, judged only from the film and the inputs:
brief and idea · script and VO plan · storyboard and pacing · plates and pictures · motion and camera · sound and mix · captions and accessibility · checks and measurement · honesty and credits.
One line each: what the process got right or missed, and the one change to the skill that would have helped most.

## What I measured vs only looked at
Two short lists.

End your reply with the average score and the top P0 in one line.
```

## Round 2+ (same reviewer)

Resume the same agent (SendMessage to its id or name), never a new one: it keeps its own calibration. Send:

```text
Round <N>. New cut: <path/to/out-rN.mp4> (+ formats). Change log: <path/to/CHANGES-rN.md>. Work folder: <path/to/review-rN/>.
Redo the full method on the new cut with the same sheet settings. Score against your own round <N-1> REVIEW.md: same categories, same scale, deltas against your previous scores. Re-check each of your previous notes (fixed / partly / not fixed / made worse) before writing new ones. Same rules: no score without frames, verify every claim, max 8 notes.
```

If the reviewer cannot be resumed (session ended), start a new one with the round 1 prompt plus its last `REVIEW.md` and this line: "Before scoring the new cut, rescore the previous cut on its three lowest categories; if you differ from the previous review by more than 1 point, say so and report both, so the deltas stay honest."

## Builder's side

- Give the reviewer the change log as claims with times ("t=6.1 s: new plate A0, the protagonist alone"), not as reasons.
- Fix every P0 and P1, then send round N+1. If two rounds in a row gain less than 0.5 on the average before it meets the quality target chosen at kickoff, change the plan (new plates, new idea, a human voice), as SKILL.md stage 8 says.
- Waivers for delivery go in `./REVIEW.md` at the project root, the file `deliver.sh` reads, one line per FAIL: `WAIVE: <the FAIL text> — <reason>`. The reviewer's round reports stay in their work folders.
- Report every round's scorecard to the user, including the rounds that went down.
