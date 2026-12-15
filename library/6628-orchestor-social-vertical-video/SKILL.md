---
name: orchestor-social-vertical-video
description: >-
  Produce a finished vertical edit for Reels, TikTok, or YouTube Shorts from footage or an idea.
  Use when: "turn this into a Reel", "make a TikTok cut", "make a YouTube Short", "vertical social edit", "captioned portrait video for social", "横長動画をリールに", "縦型ショート動画".
  Chain with: orchestor-video-edit (trim, reframe and captions), orchestor-generate (vertical shots), orchestor-video-timeline (assembly).
  NOT for: a resize or reframe alone (use orchestor-video-edit), a standalone generated clip (use orchestor-generate), or a standalone voiceover (use orchestor-text-to-speech).
version: 1.0.1
license: MIT
metadata:
  version: 1.0.1
argument-hint: "<video or idea> [Reels, TikTok, Shorts] [duration]"
allowed-tools: Bash
---

# Orchestor social vertical video

Deliver a 9:16 MP4 with a clear opening, legible captions, and the subject visible through each cut. Preserve meaning and any approved product reference. Add exact copy as an overlay. Check platform UI placement before labeling an export ready for that destination.

## Quick reference

| User has | Route | Note |
| --- | --- | --- |
| Landscape footage | `orc video trim`, then `orc video generate` with `luma-ray-3.2-reframe` | Use the original master for each select and keep each reframe input at most 10 s. |
| Vertical source | Reuse the selected shots | Verify framing against overlays before deciding whether to edit. |
| An idea | `orc video generate` at 9:16 | Compose for portrait from the first frame. |
| Source speech and optional music | `orc video audio-detach`, `orc music generate-default` if needed | Retain source speech and its edit boundaries. |
| Finished edit | `orc timeline plan`, `orc timeline render`, then captions | Check each platform on a phone-sized preview. |

## Workflow

1. **Setup.** Read [setup](references/core-setup.md) and confirm the workspace. Choose the exposed MCP tools or CLI. **Gate** — The required routes are available.
2. **Intake.** Inspect the original, brief, and prior decisions. Ask one batch of up to four unresolved questions with two to four choices and a recommendation each. Record defaults when unattended. If the platform is unspecified, use the shared 9:16 draft specification and identify any destination previews still needed. **Gate** — A usable source or idea, intended placement, and any required media permissions are established.
3. **Plan.** Write an edit decision list with platform, target length, source ranges, cut order, hook, captions, and soundtrack. Use the [platform guide](references/platforms.md) to choose and preview a safe area for each destination. Write the specific opening visual and any overlay that make the promise clear by second 3. Use 0–3 s as the hook window. When the footage is pending inspection, propose an opening visual such as the finished result and mark its source timecode pending. For a long master, identify highlights before splitting the horizontal selections. Check `orc video models get` for reframe or generation. **Gate** — Every shot, opening beat, and deliverable maps to the brief.
4. **Cost gate.** Quote trim and audio detach when needed, reframe seconds at the chosen resolution or native-generation seconds, optional music, any transcription, each caption pass and each timeline render. Include the 60-second minimum for a service caption pass or the local caption step at zero Orchestor credits. For reframe, new shots, and service captions, use `orc video models get <model> --json` and apply `data.model.pricing` to the billable duration at the chosen settings. If the catalog omits a rate, use a verified rate for the operation in the workspace billing unit. Before seeking approval, run `orc timeline plan --stdin --json` with planned timing and representative source URLs. Use `estimated_credits` or `estimated_usd` for the render reserve. Recheck the plan with actual media before rendering. Quote the actual selected route with job count, unit rate, each subtotal, total credits, and time if known. Recheck once measured dependencies exist. If any required price is unavailable, pause. Use one approval for the complete job unless already authorized. Unattended runs need a stated budget that covers the cut. **Gate** — Required work fits the budget even after platform variants are accounted for.
5. **Produce.** Trim before paying to reframe long footage. Check one reframed shot against the subject and overlay clearance before processing the rest. For an idea, generate portrait-native clips. Submit once, using `--wait` and a distinct `--idempotency-key` where supported. Track each job and recover the original ID after a timeout. **Gate** — The selected shots and matching audio are checked and mapped to timecodes.
6. **Judge and fix.** Apply the [rubric](references/qa-rubric.md). Start with a cut, caption position, or framing correction. Change one variable per round, check remaining approval, and stop after three rounds. Get agreement before retrying a failed paid job on a different model. **Gate** — Each remaining defect has a recorded status.
7. **Assemble.** Use the [workflow](references/workflow.md) to render at 1080 × 1920 and 30 fps unless the brief specifies another supported output. Lock timing before adding reviewed captions. Preview with each platform's UI overlay and check the first 3 s at phone size, muted and with sound. Use a shared export only when it passes for every named platform. **Gate** — Each delivery file is playable and passes for the placement on its label.
8. **Deliver.** List files by platform and include the checks below. **Gate** — Each link has tested dimensions, runtime, caption status, and any caveat.

## Command forms

For a local MP4, use `orc files upload-url create --content-type video/mp4 --size-bytes BYTES --filename FILE --json` after replacing `BYTES` and `FILE` with the actual values. Follow [media inputs](references/core-media-inputs.md) to transfer the file and use the returned `public_url`.

Use the same program for `orc timeline plan --stdin --json < timeline.json` and `orc timeline render --stdin --json < timeline.json`. Track the render with `orc jobs status JOB_ID --json` and fetch it with `orc jobs result JOB_ID --json`.

Use the [workflow](references/workflow.md) for full examples. Use `--dry-run` to preview exact requests. The preview contains no price. Use dedicated rates for trim, detach, transcription and optional music.

| Stage | Command form |
| --- | --- |
| Select | `orc video trim --video-url MASTER_URL --start IN --end OUT --precision exact --audio keep --json` |
| Reframe | `orc video generate --model luma-ray-3.2-reframe --video-url SELECT_URL --aspect-ratio 9:16 --resolution 1080p --prompt PROMPT --wait --idempotency-key KEY` |
| Generate | `orc video generate --model MODEL --prompt PROMPT --aspect-ratio 9:16 --duration-seconds N --wait --idempotency-key KEY` |
| Preserve speech | `orc video audio-detach --video-url SELECT_URL --export-format wav --json`. For transcription when needed, use `orc stt transcribe --audio-url AUDIO_URL --idempotency-key KEY --json`. |
| Render | `orc timeline plan --stdin --json` then `orc timeline render --stdin --json` with the same program body, including dimensions and FPS as JSON fields. |
| Captions | `orc video generate --model veed-subtitles --video-url CUT_URL --duration-seconds N --captions 'JSON' --wait --idempotency-key KEY`. Put `style`, `position`, and reviewed `srt` inside the captions JSON. Use a local subtitle-capable editor when precise margins are needed. |

Poll trim, audio-detach, transcription, and timeline render by job ID. Their CLI commands have no `--wait`.

## Intake options

| Missing decision | Options |
| --- | --- |
| Placement | **Recommended:** use the named platform. Otherwise offer Reels, TikTok, Shorts, or a shared cut checked on all three. |
| Source | **Recommended:** provide the highest-quality original. For a new video, offer an idea or approved storyboard. |
| Duration | **Recommended:** a 15–30 s cut for a single idea. Offer a shorter hook-led cut or the stated platform-specific target. |
| Sound | **Recommended:** preserve speech and add captions. Offer a cleared instrumental bed or a silent edit with authored text. |

## Deliver

Use the user's language and preserve IDs and flags. State platform, exact runtime, pixel dimensions, caption status, and preview checks. Add a job summary with assets, total spent versus quoted, and the next useful adjustment if a gap remains.

```text
**<platform deliverable> × n** — <url>
- Model: <id> · Cost: <credits> credits · Job: <job id>
- Checks: <rubric rows passed>
- Known gaps: <or none>
```

## Errors

| Failure | Action |
| --- | --- |
| Landscape source exceeds the reframe limit | Trim at shot boundaries, measure each source, and quote the new job count. |
| Reframe loses the subject or required text | Adjust the select or framing on the master. Offer a contained layout if the full composition is required. |
| Captions sit under UI | Move the cues and preview the exact platform variant again. |
| Model unavailable or `402` | Stop paid work. Keep passing assets and report the blocker. |

For shared failures, read [errors](references/core-errors.md).

## Common mistakes

- Deriving one platform cut from an already captioned export for another.
- Starting with an intro slate before showing the hook.
- Assuming the reframe result preserved the source audio.
- Checking captions in a full-size player with the platform overlays hidden.

## References

- Read before connecting. [Setup](references/core-setup.md)
- Read before tracking or recovering a job. [Jobs](references/core-jobs.md)
- Read before quoting or spending. [Cost](references/core-cost.md)
- Read before passing a file or URL. [Media inputs](references/core-media-inputs.md)
- Read before recovering from a shared error. [Errors](references/core-errors.md)
- Read before selecting cuts, quoting, or producing. [Workflow](references/workflow.md)
- Read before selecting durations and placing text. [Platform guide](references/platforms.md)
- Read before checking the exports. [QA rubric](references/qa-rubric.md)
