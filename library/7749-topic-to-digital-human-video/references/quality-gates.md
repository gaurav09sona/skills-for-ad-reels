# Quality Gates and Decision Rules

## Evidence gate

The research result determines whether production is allowed:

| Status | Action |
|---|---|
| `verified` | Proceed; still preserve source caveats. |
| `partial` | Proceed only when the script explicitly distinguishes confirmed facts from unverified details. |
| `not_verified` | Stop before TTS. Do not fabricate a script around the user's premise. |

Prefer official records and primary data, then major media. Use lower-tier sources only as leads or secondary context. A real screenshot is not automatically reliable evidence; source quality still matters.

Reject or replace screenshots that are irrelevant, inaccessible, spam-like, duplicated, dominated by cookie/login overlays, or inconsistent with the exact claim. Keep source ID, URL, title, capture time, and supported claim with every chosen visual.

## Script gate

Every major claim in the selected script must map to at least one evidence card and supporting source. For causal language, identify:

1. trigger or initiating event;
2. structural condition;
3. amplification mechanism;
4. what remains unknown or merely correlated.

Avoid causal certainty when the package only establishes timing or co-occurrence. Preserve phrases such as “现有公开信息尚不能完全确认” for partial results.

The hook may sharpen the question, not exaggerate the answer. Do not overload a short script with every discovered fact.

## Voice gate

Before external upload:

- Qwen output is audible, natural, and complete.
- Names, dates, percentages, tickers, and technical terms are pronounced correctly.
- ASR comparison passes or every mismatch has been manually explained.
- The full narration and 15-second preview are saved in the topic directory.
- The canonical script remains the subtitle source of truth.

## Mandatory paid-action gate

HeyGen is the paid bottleneck. Before a new job, show the user:

- exact selected script hash/version;
- voice preview and full narration path;
- portrait thumbnail/path;
- opening and ending text/durations;
- total paid seconds and estimated cost using the user's current quoted rate;
- whether image/audio/video assets will be reused.

Require an explicit “继续/确认生成” or equivalent. Approval applies only to the reviewed inputs. A changed script, voice segment, or portrait invalidates it.

Do not submit a paid full-talking-head video when the product design calls for bookends plus evidence visuals.

## Presenter gate

Inspect downloaded HeyGen footage before composition:

- lips track the generated speech;
- face and hands do not deform;
- framing is stable and suitable for 16:9;
- no frozen or black frames occur at joins;
- opening/ending split points align with known audio boundaries;
- output has no unintended duplicated audio.

If only one bookend is bad, rerender only that segment when feasible.

## Visual gate

Use authentic research screenshots in the middle. The screenshot shown at any moment should support the nearby spoken claim. Add restrained source labels when useful; do not obscure the evidence.

AI-generated imagery is allowed for a stylized cover or neutral illustration only when clearly separate from factual evidence. It must never impersonate a news photo, market screen, official document, or source screenshot.

Cover rules:

- Use the current topic as the title, shortened for readability without changing meaning.
- Prefer a real frame of the authorized presenter.
- The cover is fully visible on frame 0.
- No transparent fade over black before or after it.

## Caption gate

- Text exactly follows `script-canonical.txt` except approved display punctuation.
- Cue timing is aligned to real speech and silence.
- No line appears before its word is spoken or remains through a long pause.
- Proper nouns and numbers are manually checked.
- Captions remain readable over presenter and screenshots.
- First and last spoken words both receive captions.

If timing drift grows over the video, do not apply one global shift. Re-align cue boundaries using pauses and local anchors.

## Final technical gate

Validate:

- MP4 opens and decodes;
- H.264 video at 1280×720, 16:9;
- AAC audio exists and is audible;
- rendered duration matches the timeline within one frame;
- frame 0 is the cover, not black;
- transitions contain no unintentional black flash;
- intro and outro lips remain synchronized;
- CTA lasts about three seconds;
- no watermark, debug UI, browser chrome, or private key appears.

Inspect representative PNGs/contact sheets from the start, every transition class, the middle, the final spoken line, and the CTA.

## Revision-cost routing

| Problem | Earliest stage to redo | HeyGen charge expected? |
|---|---|---|
| Bad fact or changed conclusion | Research/script | Yes, only affected bookend if spoken there |
| Mispronunciation | Spoken script/TTS | Yes, only affected bookend if spoken there |
| Subtitle wording/timing/style | Remotion captions | No |
| Bad source screenshot | Research visual/Remotion | No |
| Cover or CTA change | Remotion | No |
| Encoding/dimension issue | Render | No |
| Presenter lip-sync/deformation | HeyGen affected segment | Possibly |

Always inspect saved hashes and state first. Never pay again for an unchanged image-plus-audio combination.
