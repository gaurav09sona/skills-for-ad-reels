# Footage review & storyboards

Use this before planning a new project. The user's instructions and project brief take priority. Preserve approved choices across revisions unless the user asks to change them.

## Review the footage before editing

- Inspect every relevant source for duration, resolution, frame rate, orientation, pixel aspect ratio, audio channels, and recording quality.
- Review the footage and speech across the recording. A contact sheet alone is insufficient to assess delivery, sound, timing, or the quality of cuts.
- Transcribe spoken content when useful. Check the spoken language, names, terminology, and timestamps. Distinguish setup chatter, false starts, repeated takes, and production notes from usable material.
- Identify the strongest hooks, useful explanations, examples, stories, and conclusions. Note missing context, screen recordings, or other supporting material.
- Check for room echo, noise, clipping, unequal microphones, and audio/video delay before choosing an audio treatment.

## Recommend the number of clips and propose a storyboard

Start with a concise assessment of how many worthwhile, self-contained Reels or shorts the footage supports. Base the count on distinct ideas and complete payoffs, rather than a fixed quota. Recommend fewer strong clips when the material does not support more.

For each proposed clip, provide:

| Field | Include |
| --- | --- |
| Clip ID and priority | Recommended production and publishing order |
| Working title and angle | The main idea and why it is useful to the intended audience |
| Opening hook | A strong opening supported by the recorded content |
| Source selections | Filenames and approximate source in/out timestamps, measured from file start |
| Estimated duration | Usually 30–60 seconds; use the length the idea needs and flag exceptions |
| Story beats | Hook, context, explanation or example, payoff, and a suitable closing |
| Visual treatment | Framing, title, captions, graphics, B-roll, and planned zooms |
| Assets and gaps | Available assets, proposed additions, and missing material that matters |

Explain whether the same edit suits both platforms or whether a platform-specific version would help. Identify optional clips separately from the recommended set, and avoid near-duplicate clips without a clear purpose.

Present the recommendation before full editing and retain the storyboard in `compositions/`. If the user requests only a proposal, deliver the proposal. If the user asks for finished videos, proceed with the recommended plan unless they explicitly request a review before editing. Do not add routine approval gates.

## Example starting prompt

> Use the video-editing skill: review the footage in `sources/`, and check `assets/` and `references/`. Recommend how many strong Instagram Reels or TikTok shorts the material supports and propose a storyboard for each. Then create the recommended edits using these rules. Choose suitable tools, preserve the originals, and verify the finished exports before delivery.

For a storyboard-only task, end the prompt with: **“Propose the clips and storyboards first; do not render yet.”**
