---
name: ue-cine-dialogue-subtitles
description: "MUST use when dialogue text or audio is placed on a Sequencer timeline (UMovieSceneTextTrack, UMovieSceneAudioSection) and proven with a CCGS_CINE DIAL line. Subtitle plugin: ue-audio-subtitles. No UMovieSceneDialogueTrack exists."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [narrative-director, localization-lead, writer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Sequencer, Movie Render Pipeline and the other official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Narrative (official Sequencer text and audio sections, plus captions plugin hand-off). Complements `ue-audio-subtitles` and `disc-dialogue-systems`.

# Sequencer dialogue and subtitle hooks

Engine-neutral dialogue graphs stay in `disc-dialogue-systems`. SoundBase-driven closed captions stay in `ue-audio-subtitles` (plugin `SubtitlesAndClosedCaptions`: experimental on 5.7.4, beta on 5.8.4, `EnabledByDefault` false). This skill is the Sequencer hook: official text and audio sections on a `ULevelSequence`, with a proof line.

Official types on both pins in the engine MovieSceneTracks module:

- `UMovieSceneTextTrack` — `Engine/Source/Runtime/MovieSceneTracks/Public/Tracks/MovieSceneTextTrack.h`
- `UMovieSceneTextSection` — `.../Sections/MovieSceneTextSection.h`
- `UMovieSceneAudioSection`

A separate plugin `MovieSceneTextTrack` exists on both pins and is marked experimental. If a brief requires enabling that plugin, do so only after technical-director sign-off, a lock, and "May I write this to [path]?". Do not invent `UMovieSceneDialogueTrack` — that name was not found in the scoped official trees.

When captions must also appear at runtime, follow `ue-audio-subtitles` for `bSubtitlesEnabled` and the captions plugin. Do not re-specify that plugin here.

On both pins use `-RenderOffScreen` (real RHI, off-screen), never `-nullrhi`.

The host must print:

`CCGS_CINE DIAL pin=<5.7.4|5.8.4> text_sections=<int> audio_sections=<int> ok=<0|1>`

FAIL if the line is missing, if both counts are 0 when dialogue was required, or if `ok` is 0.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UMovieSceneTextTrack`, `UMovieSceneTextSection`, `UMovieSceneAudioSection` | available | available |
| Plugin `MovieSceneTextTrack` (experimental, optional) | present | present |
| `UMovieSceneDialogueTrack` | not found in scoped roots | not found in scoped roots |
| Captions plugin / `bSubtitlesEnabled` (hand-off to `ue-audio-subtitles`) | available (experimental plugin) | available (beta plugin, path moved out of Experimental) |

## Related skills

- `ue-audio-subtitles`
- `disc-dialogue-systems`
- `ue-cine-sequencer-authoring`

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Sequencer dialogue or on-timeline text/audio hooks must be authored or proven with `CCGS_CINE DIAL`. Do NOT use it for: the captions plugin itself (`ue-audio-subtitles`); engine-neutral dialogue graphs (`disc-dialogue-systems`); inventing `UMovieSceneDialogueTrack`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the sequence, whether text sections, audio sections, or both are required, and whether runtime captions also need `ue-audio-subtitles`.
3. Confirm `UMovieSceneTextTrack` / `UMovieSceneTextSection` and `UMovieSceneAudioSection` on this pin. Enable the experimental `MovieSceneTextTrack` plugin only if the brief requires it, after sign-off and a lock.
4. Author or inspect the official sections. Do not invent `UMovieSceneDialogueTrack`. Hand captions off to `ue-audio-subtitles` instead of restating that plugin.
5. Capture `CCGS_CINE DIAL`. Use `-RenderOffScreen` on both pins. FAIL if required section counts are 0 or `ok` is 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on either pin; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_CINE DIAL` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UMovieSceneDialogueTrack`; it was not found in the scoped official trees.
- NEVER enable the experimental `MovieSceneTextTrack` plugin without sign-off.
- NEVER redo the Subtitles And Closed Captions workflow; that is `ue-audio-subtitles`.

### 4. Definition of Done (evidence required)

- Required evidence: the sequence path, official text and audio section types, experimental-plugin state if used, the launch command, and a `CCGS_CINE DIAL pin=... text_sections=... audio_sections=... ok=...` line.
- FAIL if the line is missing, if required section counts are 0, if an unsourced dialogue-track class was used, or if `ok` is 0.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Text hooks use `UMovieSceneTextTrack` / `UMovieSceneTextSection` when required
- [ ] Dialogue audio uses `UMovieSceneAudioSection` when required
- [ ] `UMovieSceneDialogueTrack` was not used
- [ ] Captions plugin work was handed to `ue-audio-subtitles`
- [ ] Host used `-RenderOffScreen` (both pins)
- [ ] `CCGS_CINE DIAL` matches the written section counts

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Engine text and audio section types are present. Plugin `MovieSceneTextTrack` is experimental. The captions plugin is experimental. A live dialogue pass was not executed in this staging pass. |
| 5.8.4 | The same engine text and audio types are present. Plugin `MovieSceneTextTrack` remains experimental. The captions plugin is beta and no longer under the Experimental folder (still handled by `ue-audio-subtitles`). A live dialogue pass was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the captions plugin is experimental; do not silently enable it from this skill.
- 5.8.4: the captions plugin status and folder changed — still use `ue-audio-subtitles`, do not copy those steps here.
- Both pins: a text track is not a branching dialogue runner (`disc-dialogue-systems`).

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `MovieSceneTextTrack.h`, `MovieSceneTextSection.h`, `UMovieSceneAudioSection`. Experimental plugin `MovieSceneTextTrack.uplugin` noted separately.
<!-- skill-contract:end -->
