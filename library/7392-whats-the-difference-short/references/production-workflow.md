# Production workflow

## Topic package

Store every production under `public/videos/<video-id>/`:

```text
content.json
narration.txt
video.json
publishing.md
sources/SOURCES.md
assets/reference/
assets/presenter/
images/scene-01.png
audio/voiceover.wav
audio/voiceover.json
audio/captions.json
output/<video-id>.mp4
```

## Order of operations

1. Verify the concepts and save sources.
2. Write the narration and storyboard.
3. Scaffold the topic directory.
4. Generate or acquire the example imagery and create complete scenes in the signature stickman layout.
5. Generate the Kokoro voiceover.
6. Synchronize the manifest and captions from audio timing.
7. Regenerate the Remotion registry.
8. Validate all required files.
9. Preview representative frames.
10. Render only when requested.
11. Write publishing metadata.

## Failure handling

- If an image tool is unavailable, create labeled placeholder slots and state which scenes need images.
- Never silently replace the stick-figure format with a generic slideshow, stock template, or photorealistic presenter.
- If web access is unavailable, proceed with user-supplied assets or placeholders; do not invent citations.
- If Kokoro is unavailable, preserve `narration.txt` and `video.json`, report the exact dependency failure, and leave the project renderable without audio.
- If an optional caption file is missing, disable captions instead of crashing.
- Never silently overwrite a completed topic package. Use `--force` only after confirming replacement is intended.
