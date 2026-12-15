---
name: ugc-video
description: Make talking-head UGC videos with Maxfusion. Use when the user asks for a UGC ad, talking head, spokesperson, testimonial, or presenter video from a script or audio.
---

# UGC talking-head video

Generate speech with `maxfusion_generate_speech` (or take the user's audio), then call `maxfusion_generate_audio_driven_video` with an actor image and the audio. For local files, upload via `maxfusion_upload_asset` first.

## Examples

```
Turn this 20-second script into a UGC testimonial with a woman in her 30s, 9:16
Use my voice sample and this actor photo to read the hook
Make the actor in this video say the new script instead
```
