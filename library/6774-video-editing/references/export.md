# Export, verification & delivery

## Export and verification

Default delivery: MP4, H.264 video, AAC audio, 1080 × 1920, square pixels, and correct 9:16 display geometry. Use web-friendly playback settings and numbered exports such as `topic-reel-01-v01.mp4`.

Before delivering:

- Confirm stored dimensions **and** playback geometry: sample aspect ratio **1:1**, display aspect ratio **9:16**, and no unintended rotation or crop metadata. Check the encoded stream and frames, especially after stacking, padding, scaling, zooming, or concatenating clips. Dimensions alone are not sufficient.
- Explicitly reset pixel aspect ratio after transformations that can change it, and in the final composition. Do not rely on inherited metadata from an intermediate layer.
- Decode the full final export and check for errors, unexpected black frames, freezes, missing media, and incorrect duration.
- Review playback across the complete edit, including every cut and zoom. Inspect the first and last frames, the tightest framing, moving title masks, caption placement, diagrams, and logo position.
- Listen to the exported audio for echo-reduction artifacts, clipping, intelligibility, abrupt transitions, and synchronization. Check measured loudness and peaks.
- Confirm captions match the exported speech and that source cuts do not truncate words or change meaning.
- After revisions, check the changed parts and any affected transitions. Verify that approved audio or picture remained unchanged when applicable.
- Record what was actually checked. If playback or listening is unavailable, state that limitation rather than claiming a complete audiovisual review.
- Fix observed problems before delivery. Do not label an export as verified merely because rendering completed.

## Delivery and reusable project records

- Provide clear links to the finished videos and subtitle files. Include a cover image when useful or requested.
- Briefly summarize the chosen clips, meaningful editing choices, and any material source limitations.
- Keep the storyboard, source timestamps, export settings, asset provenance, and reproducible edit instructions or editable project files in `compositions/`.
- Preserve earlier exports for comparison. Make new revisions separately and identify the recommended latest version clearly.
- Creating an export does not authorize publishing. Publish or send videos externally only when the user requests it.

