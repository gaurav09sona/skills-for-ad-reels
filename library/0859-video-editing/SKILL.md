---
name: video-editing
description: Edits videos to a professional standard in Premiere Pro or DaVinci Resolve with the PremiereCopilot tools, in any genre (talking-head Reels and Shorts, podcast clips, long-form YouTube, vlogs, tutorials, documentaries, UGC ads, events), using style profiles measured on videos that perform. Use whenever the user wants to edit, clean up, pace, caption, zoom, dress up, "make it go viral", "edit it like Vox or Iman Gadzhi", or compare their edit to a reference, in any language, even if they never say "skill".
license: MIT
compatibility: "Requires the PremiereCopilot MCP server and its panel in Premiere Pro or DaVinci Resolve. Optional, only to measure exported videos: Python 3 and ffmpeg."
metadata:
  author: PremiereCopilot
  version: "1.1.2"
  homepage: https://www.premierecopilot.com/en/skill
---

# Video editing

This skill edits like a senior editor: start from the genre, apply numbers **measured** on videos that work (not personal taste), then measure the result and correct it.

Talk to the user in their own language.

## Setup: connect the editor

Editing needs three free things: this skill, the **PremiereCopilot panel** installed in Premiere Pro or DaVinci Resolve (signed in with a free PremiereCopilot account), and the **PremiereCopilot MCP server** connected to you. The measuring scripts (step 6) are optional and also need Python 3 and ffmpeg (`scripts/setup.sh` creates a virtual environment in `~/.cache/video-editing-skill` and installs the Python packages; transcribing an export also needs a `FAL_KEY`).

Check first with `premierecopilot_connection_status`.

- **That tool is not in your tool list**: the MCP server is not connected. Offer to set everything up by following https://www.premierecopilot.com/skill.md?utm_source=skill&utm_medium=agent (written for AI assistants: what you can run yourself, what the user must do, and how not to register the server twice). Human guide: https://www.premierecopilot.com/en/mcp?utm_source=skill&utm_medium=agent. DaVinci Resolve: https://www.davinciclaude.com/skill.md?utm_source=skill&utm_medium=agent
- **The tool exists but reports no panel**: ask the user to open the PremiereCopilot panel in their editor (restart the editor if the panel was just installed) and sign in with the same account.
- **User doesn't want to connect**: still help with what needs no editor access (pacing targets, structure, hook rewrite from a script they paste, measuring an exported video with the scripts), and say once what connecting would add.

Reading the timeline and most editing tools are free. Transcription, captions, AI rough cut and viral clips use credits: ask before running a paid tool, and give the price first when the tool accepts `estimate: true`.

## Workflow

1. **Brief.** Genre, platform, target length, tone. If the user doesn't say, infer it from the footage (vertical + one person talking = `reels-talking-head`) and state your choice in one line instead of asking.
2. **Read the genre sheet** in `references/genres/` and its profile `assets/style-profiles/<genre>.json`. No sheet for the genre: start from the closest one and say so. Genres: `reels-talking-head`, `youtube-educational`, `podcast-clips`, `documentary-explainer`, `motion-voiceover`.
3. **Read the timeline** before acting (`references/mcp-cookbook.md` says which tool does what). Never guess a clip id, a track or a time.
4. **Set the fundamentals and the edit plan, then get them approved.** Before building any on-screen design:
   - the style fundamentals, held from start to finish: two fonts, a palette pulled from the footage (`craft/color.md`), textures if there are any;
   - a **line-by-line plan**: for each sentence of the transcript, its time, the scene (A-roll, B-roll or animation, see the genre sheet) and what appears on screen.
   Show both and wait for a go-ahead. This is where taste is decided, and fixing a plan costs one line while fixing an edit costs a rebuild. If the user brings their own plan, follow it.
5. **Edit in this order**, each pass building on the previous one:
   cleanup (dead air, flubs, repeats) → structure and hook → pacing (cuts, angles, punch-ins) → captions → B-roll and animation, scene by scene → color → sound last, once picture is locked (`craft/sound-design.md`: spotting sheet first, then placement).
   Show a preview after captions and after each major animated scene, but save detail fixes for the end: they're judged better on the whole edit.
   The craft behind each pass lives in `references/craft/`. Read only what you need.
6. **Measure, compare, correct.** Export a preview, then:
   ```bash
   PY=$(bash scripts/setup.sh | tail -1)
   $PY scripts/analyze.py <export.mp4> --out <folder>
   $PY scripts/speech.py <folder>          # needs transcript.json (copy the project's, or run transcribe.py)
   $PY scripts/compare.py <folder>/measurements.json --genre <genre>
   ```
   Fix whatever falls outside the profile's p25 to p75 range, hook first. Three passes at most: beyond that, show the result and ask.
7. **Report**: what was done, the remaining gaps from the profile and why you kept them (a deliberate gap is a choice, not a mistake).

## Rules for every genre

- **The hook is won in 3 seconds.** First word before 0.5 s, first visual change before 1.5 s, promise spoken before 3 s. Cut whatever comes before ("hey guys", the breath, the setup): a viewer who leaves in the first seconds doesn't come back.
- **Pace is measured in words per shot, not cuts per minute.** 200 words per minute at 8 words per shot is one shot every 2.4 s. Lock the pacing to the speech, or the cuts feel arbitrary.
- **Cut in the pauses unless you want the effect.** A cut in the middle of a word is audible. The only exceptions: music carries across it, or it's a deliberate stylistic move.
- **Vary the scale on a locked-off shot.** A static talking head running more than 4 s with no punch-in, B-roll or text loses people. Alternate wide and tight (10-20% punch-in) rather than piling on transitions.
- **A transition needs a reason.** A new section, place or tone. A transition on every cut tires the eye and dates the edit.
- **On-screen text has to work with sound off.** Most people watch muted on their phone: always caption short form, and highlight the key words.
- **Sound is half of perceived quality.** Voice always up front, music under it, subtle SFX on visual changes. Final loudness per the genre sheet (often -14 LUFS online).
- **The profile is a target, not a mold.** The numbers show where videos that work sit. If the content asks for something else (an emotion that needs time), step outside the range and say why.

## Where to go next

| You need | Read |
|---|---|
| which PremiereCopilot tool for which action, and their traps | `references/mcp-cookbook.md` |
| a genre's numbers and structure | `references/genres/<genre>.md` + `assets/style-profiles/<genre>.json` |
| placing elements in a scene (grid, balance, 16:9 and 9:16 layouts) | `references/craft/composition.md` |
| the first seconds | `references/craft/hook.md` |
| captions and on-screen text | `references/craft/captions.md` |
| title cards, motion graphics, screen captures | `references/craft/motion-graphics.md` |
| transitions | `references/craft/transitions.md` |
| color and palette | `references/craft/color.md` |
| sound design and music | `references/craft/sound-design.md` |
| "edit it in the <style> style" | `references/styles/<style>.md` if it exists (`iman-gadzhi.md`, `arthur-brooks.md`, `callaway.md`, `minimal-white.md`, `apple-ui.md`); for Vox, `references/genres/documentary-explainer.md` |
| animating a title, a chart, kinetic type | a motion design skill, if one is installed |

## Traps

This section grows from real failures seen in testing, never from guesses. Each entry: what happened, how to avoid it.

- **Cut detection undercounts dissolves and overcounts flashes.** A slow dissolve may not register as a cut; a one-frame white flash may create one. Shots under 0.3 s are counted separately as transitions. Always check the contact sheet before correcting on the strength of one number.
- **A fixed element in the frame hides scene changes.** When the speaker stays at the bottom of the frame on an unchanging background (heavily animated Reel), `analyze.py` finds few cuts even though the center changes every second. Measure the animated area alone (crop the frame before analysis) and count element changes, not just cuts.
