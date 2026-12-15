# Workflow state

Maintain `workflow-state.json` at the project root.

```json
{
  "schemaVersion": 2,
  "projectName": "example",
  "source": {
    "path": "input/source.srt",
    "cueCount": 46,
    "durationMs": 53266
  },
  "output": {
    "width": 2048,
    "height": 1536,
    "fps": 30,
    "format": "mp4",
    "codec": "h264",
    "audio": false,
    "captions": false,
    "visualSystem": "nik-auto-animation-v2",
    "theme": "dark"
  },
  "stages": {
    "ingest": "passed",
    "storyboard": "pending",
    "timeValidation": "blocked",
    "visualDesign": "blocked",
    "animation": "blocked",
    "screenshotQa": "blocked",
    "preview": "blocked",
    "export": "blocked"
  },
  "currentVersion": null,
  "updatedAt": "ISO-8601"
}
```

Allowed values are `pending`, `passed`, `failed`, and `blocked`.

## Gates

- Keep `visualDesign`, `animation`, `screenshotQa`, `preview`, and `export` blocked until `timeValidation` passes.
- Keep `preview` and `export` blocked until `screenshotQa` passes.
- Keep `export` blocked until a version snapshot exists.
- Set a stage to `failed` when evidence exists; write the reason into the corresponding report.
- Do not mark a stage `passed` based only on intent or generated text.

## Versioning

Archive these files into `versions/vNNN/`:

- `storyboard.json`
- `storyboard.md`
- `animation.html`
- `qa/qa-report.md`
- `workflow-state.json`

Never delete older versions. Use the next numeric version. Store the accepted version number in `currentVersion`.

## Revision routing

- Meaning or source mapping change: repeat B–F.
- Timing change: repeat C, E, and F.
- Visual-only change: repeat D–F.
- Motion-only change: repeat E–F.
- Export-only change: repeat H after confirming the accepted HTML is unchanged.
