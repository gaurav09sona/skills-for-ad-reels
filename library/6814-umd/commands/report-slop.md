# /report-slop

Use when: the user wants a diagnosis of a video or a UMD project without changes. **This command changes nothing**: no edits, no renders over existing files.

## Steps
1. **Locate the input:** a video file, and a project directory if there is one (`storyboard.md`, `style.json`, `score.json`, `assets.md`, source).
2. **Run the evidence pack** into a new folder:
   `node tools/report.mjs <video> [--project <dir>] [--contract contract.json] --out report/round-1`
3. **Open the images** it writes: the contact sheet and, if there is audio, the cue-map image when a cue map exists. Judge only what you opened.
4. **Read against the ban list** ([bans](../references/bans.md)): Tier 0 first (correctness), then Tier 1 (the cheap-motion tells), then Tier 2 (house style). Add a finding for each ban you can see that no tool covers, citing the frame or time.
5. **Mode audit:** for each shot say whether it is 2D, 3D or blend and whether it should be. Flag a flat slideshow (same layout, camera and transition in a row), 3D with no claim, and a long piece with one mode ([direction](../references/direction.md)).
6. **Default-to-beat audit:** list which of the genre defaults the video uses (dark ground, glow blobs, pills, rings, slide-ins, one spring everywhere, slow push-in on every shot, hook-problem-solution-CTA).
7. **Write the report** in plain words.

## Report format
- **Verdict** in one or two sentences.
- **Findings ranked** 4 (a floor is broken) to 1 (polish), each with the frame number or time and the evidence file path. Group by cause, not by tool.
- **What works**, so a fix does not remove it.
- **Unverified:** everything not opened, heard or measured, with the reason.
- **Fix order**, top three, each small.

## Rules
- A passing check is a measurement, not quality. Never report a score as quality.
- Do not invent a finding without evidence; do not hide a failed check.
- Audio sync and taste cannot be confirmed by a script: say so.
