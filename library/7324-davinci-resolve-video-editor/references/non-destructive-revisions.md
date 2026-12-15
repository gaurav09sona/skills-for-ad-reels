# Non-Destructive Resolve Revisions

## Contents

- Revision contract
- Plan format
- Track replacement
- Asset handling
- Render safety
- Recovery

## Revision Contract

Treat every substantial user revision as a new timeline version:

1. Find the exact approved source timeline.
2. Export a DRP backup before changing project state.
3. Duplicate the source timeline with a descriptive version name.
4. Clear only explicitly listed tracks.
5. Import and place replacement assets.
6. Preserve unrelated picture, grades, effects, markers, and audio tracks.
7. Save, render, and QC the new version.

Never delete the previous timeline merely because the new revision renders successfully.

## Revision Plan

Use `scripts/generate_resolve_revision_lua.py` with JSON shaped like:

```json
{
  "project": "Beach Club Ad",
  "source_timeline": "Beach Club Ad v4",
  "timeline": "Beach Club Ad v5 - English Graphics",
  "backup_dir": "C:/work/backups",
  "clear_tracks": [
    {"type": "video", "track": 2}
  ],
  "assets": [
    {
      "kind": "overlay",
      "name": "English Intro",
      "path": "C:/work/intro.mov",
      "record_frame": 0,
      "duration_frames": 75,
      "track": 2
    }
  ],
  "track_names": [
    {"type": "video", "track": 2, "name": "English graphics"}
  ],
  "markers": [
    {"frame": 0, "duration_frames": 75, "color": "Green", "name": "BRANDING", "note": "English brand lockup"}
  ],
  "render": {
    "target_dir": "C:/work/outputs",
    "custom_name": "beach_club_v5",
    "preset": "H.264 Master"
  }
}
```

Use `pool_only: true` to import a full source file without placing it on the timeline.

## Track Replacement

- Music revision: clear A1/A2 only; keep sound design and ambience unless the new final mix already includes them.
- Graphic revision: clear the graphic track only; preserve impact flashes or adjustment layers on separate tracks.
- Caption revision: remove test subtitle tracks before adding burned-in graphic captions.
- Logo revision: replace only the logo/brand track and preserve CTA timing.

Set the approved mix or picture track enabled. Keep source/reference tracks disabled and named clearly.

## Asset Handling

- Use absolute paths in revision plans.
- Convert audio to 48 kHz PCM WAV for predictable frame-accurate placement.
- Use QTRLE/ARGB MOV for transparent overlays when still-image duration or alpha behavior is unreliable.
- Keep replacement assets in a versioned workspace directory instead of overwriting files already referenced by earlier timelines.

## Render Safety

Load an installed preset first. Override only portable settings unless the local Resolve docs confirm exact keys. Check `SetRenderSettings`, `AddRenderJob`, and `StartRendering` results.

Prepared H.264 video segments and PCM audio usually render more reliably than camera-original HEVC clips with rotation/timecode metadata.

## Recovery

If a revision script fails:

- keep the duplicated timeline for inspection if it contains useful partial work;
- do not delete the source timeline;
- inspect the printed failing asset or API call;
- rerun with a new version name after fixing the plan;
- restore from the exported DRP only when project state is actually damaged.
