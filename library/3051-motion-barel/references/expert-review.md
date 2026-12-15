# Review by the built-in experts (on request, after the render, before delivery)

It is not automatic: the skill offers it at the final stop. Recommended before a public release, unnecessary for a test or a mock-up. A short version is possible if the user prefers: a single expert, or all three without the cross-check.

Three experts watch the finished product, give their opinion and list the fixes. The experts are built into the skill (`experts/`): no extra skill to install.

| Expert | Sheet | Area where they have the final say |
|---|---|---|
| Director of photography | `experts/cinematographer.md` | Image: composition, virtual lighting, color, levels, smoothness |
| Sound engineer | `experts/sound-engineer.md` | Sound: intelligibility, loudness, balance, sound effects |
| Director | `experts/director.md` | Story and pacing; makes the final call on conflicts between image and sound |

On top of the three experts, two internal proofreads remain mandatory: **accuracy** (nothing made up, every sentence checked against the source and the image) and **language** (spelling, typography and style of the on-screen and voice copy, see `checks-and-review.md`).

## 1. Prepare the review pack (about 3 min)

1. `python -I scripts/dossier_revue.py renders/video.mp4 <project> review/`: one frame per shot, color and loudness per shot, overall loudness, voice-to-bed gap.
2. `python -I scripts/analyse_reference.py renders/video.mp4 review/analysis`: one frame per shot, cuts per minute, motion, loudness, cut-to-music sync, voice, the first 10 seconds at 2 frames per second.
3. `python -I scripts/detecte_sauts.py renders/video.mp4 --fps 30`: single-frame jumps and flashes.
4. `python -I scripts/verif_voix.py renders/video.mp4`: transcript of the full mix (to compare with the script text).
5. Gather in `review/`: contact sheet, `STORYBOARD.md`, `SCRIPT.md`, `BRIEF.md`, `BRAND.md`, `REFERENCE.md`.

**Freshness rule (mandatory).** The review folder is rebuilt entirely from the judged MP4, every round: never reuse a sheet, snapshot or measurement made during the build. `dossier_revue.py` writes `review/SOURCE.txt` (path, size, date and fingerprint of the MP4). Before launching the experts, check that the fingerprint matches the judged MP4 and that every image in the folder is newer than it; otherwise rebuild the folder. For the second round, use a new `review-2/` folder. Each expert quotes the `SOURCE.txt` fingerprint at the top of their notes.

## 2. Launch the three experts (in parallel, one agent each)

Text to give each agent (replace `<...>`):

```
You are the "<director of photography | sound engineer | director>" expert of Motion-Barel. First read <SKILL>/experts/<sheet>.md in full: it is your posture, your grid and your note format. Then read the folder <project>/review/: MESURES.md, mesures.json, the frames plans/NN.jpg, the analysis of the render (analysis/REFERENCE-brut.md and its contact sheets), the contact sheet, the storyboard, the script, the brief, the brand guidelines. Judge the video <renders/video.mp4> against your grid, and only within your area. If the plan chose a spot breathing mode (`references/spot-breathing.md`), check that it is respected within your area.
Return: (1) a score out of 10 with a one-sentence justification; (2) the list of notes in your sheet's format (shot, timecode, finding, evidence, severity, precise fix); (3) what works, in 3 lines. No note without evidence (frame, measurement, timecode). Read-only: the only file you write is <project>/review/notes-<expert>.md.
```

If more complete skills are installed for these three trades (image, sound, directing), the agent may consult them to go deeper on a point; the built-in sheet remains the reference for the grid.

## 3. Cross-check

One agent receives all blocking and major notes and tries to refute each one (re-reads the frame or the measurement, checks the timecode). A refuted note is discarded and recorded as such. This is the method that, on a software launch video, avoided fixing two false defects out of about twenty.

## 4. Final call

1. The **brief** and the **brand guidelines** come before any opinion.
2. Each expert has the final say **within their area**; the **director** decides what spans several areas (example: sound wants a 1 s breath, image wants to hold the logo for less time).
3. A question of **taste** is never settled on the user's behalf: it goes into the report.

## 5. Fix (with the user's approval)

- **Blocker and major**: presented to the user with the proposed fix, then fixed once approved, shot by shot (the shot's agent with the precise note, or a mix or delivery setting), then assembly, checks and a new render.
- **Minor**: fixed if it takes less than 5 minutes; otherwise listed.
- **Taste**: listed for the user.
- **Two rounds at most.** In the second round, the experts only review the fixed shots. Whatever is still open after two rounds goes into the report.

## 6. Delivered report: `EXPERT-NOTES.md`

- The three scores out of 10 (before and after fixes), with their justification.
- The fixes made, shot by shot, with the original note.
- The notes discarded by the cross-check, and why.
- Open notes: taste, cost too high, disagreement settled by the director.
- What each expert found successful.
