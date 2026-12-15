# Production and schema

## Bootstrap

Run from the workspace root. The runner uses the checked-in Remotion configuration and installed dependencies from the bilingual Shorts workspace. The project owns its composition and scene source.

```sh
python3 -B .agents/skills/code-animation-long/scripts/long.py init projects/MY_FILM
python3 -B .agents/skills/code-animation-long/scripts/long.py timeline projects/MY_FILM
python3 -B .agents/skills/code-animation-long/scripts/long.py render projects/MY_FILM --lang ta --frames 90-179
python3 -B .agents/skills/code-animation-long/scripts/long.py render projects/MY_FILM
python3 -B .agents/skills/code-animation-long/scripts/long.py verify projects/MY_FILM
```

Initialize an existing bilingual project when it already has narration and beat timings. The runner creates `code-long/src/` and `film.json`. Replace the example chapter, beats and artwork. Run `timeline` once both voices are in place. An optional `--lang en` or `--lang ta` limits a render or a check to one edition. Ranges use inclusive, zero-based frames on the finished timeline and render at half resolution into separately named proof files. Full renders use 1920 × 1080 at 30 fps with H.264 and AAC. Each master is verified before replacement.

## Film manifest

```json
{
  "chapters": {
    "C1": {"en": "A change in the sky", "ta": "வானத்தில் ஒரு மாற்றம்"}
  },
  "beats": [
    {
      "id": "B01",
      "chapter": "C1",
      "shots": [
        {"scene": "stage", "weight": 3},
        {"scene": "diagram", "weight": 2},
        {"scene": "card", "weight": 1, "text": {"en": "A turning point", "ta": "ஒரு திருப்பம்"}}
      ]
    }
  ],
  "end": {"en": "Thanks for watching", "ta": "பார்த்ததற்கு நன்றி"}
}
```

- Add a scene by registering its component in `code-long/src/scenes.tsx`. The starter includes one jointed figure, a layered landscape, a radial diagram and a localized code-rendered card. They illustrate the format and can be replaced.
- Components receive the shot-local frame, its actual localized duration in frames, the locale and optional bilingual text. Use those values for deterministic seeks. Easing, event markers, phase offsets and seeded effects should yield the same output when revisiting a frame.
- Each beat owns one contiguous window from narration start to the next beat. Within that window shot weights reserve relative time for the gesture, reveal and reading hold. The first shot covers the lead-in and the last beat covers the remaining voice. The runner appends a 2.5-second code-rendered end card. For a dedicated silent chapter card within the body, author a separate timed beat in a deliberate pause in the take. Otherwise a card can sit under speech.
- The runner reads `audio/en/vo.mp3`, `audio/en/words.json` and their Tamil equivalents. Reuse the shared voice stage or provide the files from independently recorded takes. The timing file needs duration in seconds, ordered beat objects with `id` and `start`, and ordered word objects with `text`, `start` and `end`. Beat IDs and order must agree with `film.json` in both languages. A duration or beat mismatch fails before export.
- Narration is the only media in the scaffold. For music and Foley, extend the audio mix or prepare a correctly aligned voice-and-bed mix. Preserve the leading offset and word timing. Existing sound libraries may be used. The scaffold stages only the chosen audio file in the public directory, so pictures present elsewhere in a project do not become part of the render.

## Blocking and pacing

1. Make reusable set planes with separate depth and motion. Shoot a wide view to establish geography, a medium or close-up to read weight or expression, and a diagram or insert when the explanation needs one. Maintain the ground line, eye line and prop anchors. Design a starting pose and a consequence for each long take.
2. For internal progression, assign frame cues for motivation, contact and payoff. Stagger eyes, head, arm and loose fabric so the force reads through the silhouette. In a held picture use a moving occluder, motivated light, motion within the frame or a new figure entering. Hold the result so the viewer has time to understand it.
3. Draw picture transitions from the scene where possible. A circle can carry the eye from a diagram to an object, a foreground layer can conceal a change of set, and a silhouette can change into a higher-contrast close-up. Keep transitions tested at the last outgoing and first incoming frame. Use hard cuts when the action or sound already supplies the connection.
4. Shape Tamil text as a complete word or line. For typing effects use grapheme segmentation with `Intl.Segmenter` and check the result in the encoded frame. Use font coverage, enough line height and safe margins. Recheck the same scene in both edits after captions are applied.

## Render and verify

- Review a proof range at every scene or component type, and every chapter boundary in both languages. For long takes, check the start, each event and the hold. Take a small-screen pass for readable silhouettes and graphics. Reject explicit media loads and embedded image data in artist code or imported modules. Inspect unfamiliar dependencies and browser requests.
- Render a chapter range before committing to the full production. Capturing direct code instead of decoding nested video keeps memory lower. If production must be sharded, plan frame-exact ranges in one timeline, keep the same dimensions, codec, color and fps, then assemble with one continuous narration mix. The runner's range mode is a half-size proof and is unsuitable for production concatenation.
- Verify actual file streams with the runner, index frames with the shared review helper when exhaustive frame review is needed, and inspect the first and last decoded frames. Check the encoded track for blank gaps, unexpected repeats and silence. Compare speech and subtitle cues against scene changes and validate chapter headings at their actual times. The estimated metrics are a starting point. Playback review catches wrong gestures and readable-but-mistimed cues that counts alone miss.
- `final/` receives the two masters, two SRTs and separate chapter timestamp files. Check language, names and Unicode text independently. Render a local cover or promo still from the same art source if upload packaging is requested.
