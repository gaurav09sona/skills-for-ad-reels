# Produce a social vertical video

## Plan the cut

Write a row for each source range with its destination time, on-screen action, focal point, speech, and caption. Show the result, demonstration, or question by second 3. For the remainder, keep the sequence to one idea and end with its result or approved call to action. For existing footage, inspect the master and optionally transcribe it to find a self-contained moment. Keep context that changes the meaning. A 15-second example is 0–3 s result, 3–10 s demonstration, and 10–15 s takeaway.

Use the [platform guide](platforms.md) before deciding caption placement. For a generated shot, specify `[subject and action], [first frame], [camera motion], [portrait framing and protected space]`. For a reframe, specify `[subject to track], [elements to keep visible], [how to preserve the action and setting]`. Use the real product photo as an input if provided and add exact labels later.

## Quote the selected route

Use the [cost guide](core-cost.md). Price each trim and audio-detach job using the dedicated Video Trim (`orchestor/video-trim-1.0`) and Audio Detach (`orchestor/audio-detach-1.0`) flat rates. For reframe and new shots, read `data.model.pricing` from `orc video models get <model> --json`. Apply the rate for the chosen resolution to the billable source duration per reframe shot, or use the planned generation seconds for a new shot. If the catalog omits the rate, use a verified rate for that operation in the workspace billing unit or pause. For optional music, quote the flat Music 1.0 (`orchestor/music-1.0`) rate. If transcription is needed, quote STT 1.0 (`orchestor/stt-1.0`) by started minute of source audio. Use [Orchestor pricing](https://platform.orchestor.io/pricing) for supported USD rows and confirm the workspace rate.

Run `orc timeline plan` for a started-minute render estimate. Use planned durations and sample media URLs if sources are pending. The plan checks structure and quotes the render, and the actual inputs must be measured and checked again before rendering. If using `veed-subtitles`, include each billed caption export at the selected style rate with a 60-second minimum. Price only distinct exports. Local captions add no Orchestor generation job. Check local editing and upload tools before choosing that path. Reconcile the real quantities against the approved total.

## Trim and reframe footage

Read [media inputs](core-media-inputs.md) and measure the source. Work from the clean original. Trim at shot boundaries before reframing and keep each Luma input at most 10 s. With `luma-ray-3.2-reframe`, supply the prompt, `--aspect-ratio 9:16`, and a supported resolution. Omit explicit duration to use the source length. The router accepts only 5 or 10 when this optional field is provided. Check the result for the full action, preserved composition, and actual length. For a tight original composition, propose a contained layout if a full-screen reframe cannot preserve the required edges.

The example trims seconds 2–10, reframes the resulting 8-second clip, and detaches the dialogue from that same trimmed master. Save the returned trim URL for both operations. Use source audio so any reframe-side audio changes stay out of the edit. Replace sample URLs and keys in all previews. Use the [jobs guide](core-jobs.md) for commands without `--wait`.

```bash
orc video trim --video-url https://storage.googleapis.com/example-creative-media/pj-files/master.mp4 --start 2 --end 10 --precision exact --audio keep --json --dry-run
orc video models get luma-ray-3.2-reframe --json
orc video generate --model luma-ray-3.2-reframe --video-url https://example.com/select-01.mp4 --aspect-ratio 9:16 --resolution 1080p --prompt 'Track the demonstrator and keep both hands and the work surface in frame.' --idempotency-key desk-reframe-01 --wait --json --dry-run
orc video audio-detach --video-url https://storage.googleapis.com/example-creative-media/pj-files/select-01.mp4 --export-format wav --json --dry-run
```

## Generate portrait-native shots

Use `orc video models get` to confirm 9:16, duration, resolution, and reference requirements. This opening clip shows the result immediately. For an existing portrait source that passes composition checks, assemble the original selects directly.

```bash
orc video generate --model seedance-2.5 --prompt 'Vertical close shot. The organized desk fills the frame on the opening beat. A hand sets a notebook on the clear center surface. Fixed camera. Leave the lower center clear for an overlay.' --aspect-ratio 9:16 --resolution 1080p --duration-seconds 5 --generate-audio false --idempotency-key desk-vertical-01 --wait --json --dry-run
orc music generate-default --prompt 'An eight-second instrumental bed with a quick opening beat, light percussion, no vocals.' --idempotency-key desk-music-01 --json --dry-run
```

## Assemble, caption, and export

Use measured sources saved in the workspace. Keep slots contiguous from zero. Put matched speech or source sound on the audio axis. When joining shots, use one audio part per corresponding source range, up to 20, or combine aligned parts locally into one WAV. Include matching silent spans for shots without sound. For an entirely silent cut use `"audio":{"mode":"silence","duration_seconds":8}`. Omit `duck_db` on a silent axis. Omit the soundtrack object when no music is planned.

Save the sample program as `timeline.json`. It uses one 8-second reframe and its matching source audio. Use a real saved clip and audio file.

```json
{
  "audio":{"url":"https://storage.googleapis.com/example-creative-media/pj-files/select-01.wav","duration_seconds":8},
  "video":[{"source_url":"https://storage.googleapis.com/example-creative-media/pj-files/vertical-01.mp4","start":0,"duration":8,"fit":"cover"}],
  "soundtrack":{"url":"https://storage.googleapis.com/example-creative-media/pj-files/bed.wav","gain_db":-18,"loop":true,"fade_out_seconds":1,"duck_db":6},
  "output":{"width":1080,"height":1920,"fps":30,"format":"mp4"}
}
```

```bash
orc timeline plan --stdin --json --dry-run < timeline.json
orc timeline render --stdin --json --dry-run < timeline.json
```

Run plan against the real media URLs without the preview flag. Resolve any invalid coverage or warnings. Render the same body once after approval and track its ID.

Time a reviewed SRT to the locked cut. Use original words and correct names, numbers, and line breaks. Keep cues to one or two short lines and check them at phone size. For speechless videos use short authored text when needed to convey the hook and key beats. Use local burn-in with a subtitle-capable editor when exact positioning is needed. Position an ASS style within the [safe area](platforms.md), for example on a 1080 × 1920 canvas with horizontal margins 96 and 230 pixels and a bottom-aligned style at a 720-pixel vertical margin. Check wrapped lines and visual overlap. If the preview passes with a service preset, submit the full SRT with that preset and the rounded-up measured duration (2–600 s).

```bash
orc stt transcribe --audio-url https://example.com/select-01.wav --language-code en --segmentation '{"mode":"sentence"}' --idempotency-key desk-transcript-01 --json --dry-run
orc video generate --model veed-subtitles --video-url https://example.com/desk-vertical-master.mp4 --duration-seconds 8 --captions '{"style":"simple","position":"center","srt":"1\n00:00:00,200 --> 00:00:02,200\nStart with a clear desk.\n"}' --idempotency-key desk-captions-01 --wait --json --dry-run
```

After captions, measure the exact delivered MP4 again. Check the hook muted, then play through with sound and inspect the platform UI clearance. Export a separate variant from the clean master only when a destination needs different placement, text, or timing.
