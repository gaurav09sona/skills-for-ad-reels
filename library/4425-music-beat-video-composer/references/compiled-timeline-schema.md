# Compiled timeline schema

`compiled_timeline.json` is generated only by `mvc.py compile`. It is a trusted render artifact, not a creative input.

Required identity:

```json
{
  "kind": "mbvc.compiled_timeline",
  "schema_version": 1
}
```

The compiler injects and verifies:

- processed music path and SHA-256;
- current library database path;
- output root and safe output paths;
- render configuration;
- source path, indexed duration and geometry;
- source range, target duration, and derived playback speed;
- presentation eligibility and indexed crop metadata;
- per-variant repeat authorization;
- the compiled source policy (`whole_clip` or `allow_range`).

`mvc.py render` accepts only this schema. Tasks that forbid source cutting pass `--whole-clip-only` again during render. It rechecks files, hashes, SQLite clip identity, blacklist/presentation state, timing continuity, speed math, output containment, and repeat consent before invoking FFmpeg. Edit `director_timeline.json` and compile again instead of hand-editing this file.
