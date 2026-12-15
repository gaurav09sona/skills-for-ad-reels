# Timing and animatic construction

## Frame arithmetic

Let frame rate be `num / den`. One frame lasts `den / num` seconds. Express editorial positions in integer frames; keep the rate rational throughout calculations.

Use half-open intervals. A panel `[12, 36)` contains 24 frames. A shot with 144 frames at 24 fps lasts six seconds.

For shot `i`, let duration be `D_i` and its incoming overlap be `O_i`. Use `O_0 = 0`, `start_0 = 0`, and:

```
start_i = start_(i-1) + D_(i-1) - O_i
end_i = start_i + D_i
sequence_frames = sum(D_i) - sum(O_i)
```

For example, three 120-frame shots with incoming overlaps of 0, 12, and 12 frames yield 336 frames, or 14 seconds at 24 fps. Each shot's own visible duration remains 120 frames.

Keep each overlap shorter than both adjacent shot durations. Do not let a middle shot's incoming plus outgoing overlap exceed its duration. Represent intentional multilayer composites in an editor sidecar instead of creating an accidental triple overlap.

Source handles are extra footage before and after the selected source interval. Do not count unused handles in the film runtime. Ask the animator for handles only where the production method can supply them without changing the intended performance.

## Allocation sequence

1. Allocate the master runtime among sequences, opening, ending, and credits.
2. Allocate each sequence among scenes and each scene among shots.
3. Reserve space for spoken lines, reactions, and essential actions.
4. Test the scene in an animatic, adjust, and reconcile changed totals.
5. Record the timing revision and invalidate dependent cue offsets or animation where needed.

Treat an unsized full film as a scoped planning question. Use a proposed runtime only as an explicit assumption; do not present arbitrary allocations as the user's requirement.

## Audio-first timing

Use the actual dialogue performance before tightly synchronized animation whenever possible. Preserve alternative takes and identify which is editorially selected.

Measure audio duration with an available media tool. Account for pauses and breath; do not stretch speech merely to fill a preselected shot.

Map word or phrase cues to frames only when useful for acting or lip synchronization. Preserve audio sample precision in the sound workflow; editorial frame cues are not a replacement for sample-level audio timing.

When speech is provisional, label timing confidence and describe the expected range. Recheck after voice generation, recording, or translation.

## Panel coverage

Use one track of ordered panel intervals per shot by default. Cover the whole shot without accidental holes. Introduce another track only when an intentional overlay, split screen, or transition requires it.

Separate a hold on a drawn pose from repeated image files; a hold is a timeline decision. Identify important pose changes, camera changes, and reveals in distinct panels.

Preserve original image files. Put camera moves, crops, and duration changes in the edit project or assembly specification so timing can be revised without regenerating the drawing.

## Animatic export

Discover the actual editor or command-line media tool and inspect its supported version and settings. Use its documented media import, image-hold, audio, transition, and export features.

Use the project frame rate and dimensions. Keep source image aspect ratios intact unless the planned crop is intentional. Avoid squeezing artwork to fit.

Create a review export with the agreed temporary assets and a stable filename or version. Describe incomplete shots in review notes, not as completed animation.

Inspect the output file rather than relying on a successful process exit. Confirm nonzero size, decodable streams, duration, frame rate, frame dimensions, and audio presence when expected. Play it through to catch narrative and perceptual defects.

## Review passes

| Pass | Questions |
| --- | --- |
| Story | Can the viewer follow goals, causes, consequences, and changes of emotion? |
| Silent picture | Is staging readable without dialogue explaining it? |
| Audio and performance | Do speech, reactions, movement, and silence have room? |
| Continuity | Do geography, eyelines, prop states, poses, and sound carry across cuts? |
| Production | Are clip duration, contact action, reference needs, and format requirements achievable? |
| Runtime | Does the actual export match the ledger within the explicitly allowed tolerance? |

Use silent-picture review as a diagnostic, not as a requirement that every dialogue-driven film work without words.

Keep review findings tied to shot IDs and frame ranges. After a change, recheck the affected sequence and its neighbors instead of repeatedly rebuilding every unchanged scene.
