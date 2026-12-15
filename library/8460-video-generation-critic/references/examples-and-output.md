# Examples and Output Shape

Use these examples to keep critiques concrete, bounded, and easy to act on.

## Human-Readable Template

```text
Best candidate: <file>
Decision: keep | use_with_minor_edit | regenerate_once | split_shot

Why:
<one or two sentences explaining the practical choice>

Ranking:
1. <file> - PASS/WARN/FAIL - <short reason>
2. <file> - PASS/WARN/FAIL - <short reason>

Issues:
- <file> <timestamp or "throughout"> - <severity> - <issue type>: <evidence-backed finding>

Recurring pattern:
<shared failure across candidates, or "No recurring pattern; candidate failures differ.">

Repaired prompt:
<one minimal prompt for the next generation>

Next action:
<keep, edit, regenerate once, or split into specific shots>
```

## Optional JSON Block

Include a JSON block when the user asks for structured output or when a tool/plugin will consume the result.

```json
{
  "overall_decision": "regenerate_once",
  "best_candidate": "take_03.mp4",
  "rankings": [
    {
      "file": "take_03.mp4",
      "status": "warn",
      "score": 84,
      "usable": true,
      "fatal_failures": [],
      "warnings": ["raven action is slightly rushed"]
    }
  ],
  "issues": [
    {
      "file": "take_01.mp4",
      "timestamp_start": "00:04.0",
      "timestamp_end": "00:05.2",
      "severity": "high",
      "type": "identity_drift",
      "finding": "The speaker's face changes materially after the raven enters.",
      "recommended_fix": "Delay the raven action until after the spoken line and strengthen face consistency constraints."
    }
  ],
  "recurring_failure_pattern": "The secondary raven action competes with the primary speaking beat.",
  "repaired_prompt": "Medium close-up of the same rugged Viking founder speaking directly to camera...",
  "next_action": "regenerate_once"
}
```

Use scores only as rough ranking aids. Do not let a numeric score override fatal failures.

## Example 1: Talking Character With Dialogue

User:

```text
Use video-generation-critic.

Base prompt:
Medium close-up of a rugged Viking founder speaking directly to camera in a torchlit hall. He says: "Most teams do not need another dashboard. They need to know what changed." A raven drops a scroll near the end. Cinematic, funny, premium ad style, no subtitles.

Videos:
take_01.mp4
take_02.mp4
take_03.mp4
take_04.mp4
```

Output:

```text
Best candidate: take_03.mp4
Decision: use_with_minor_edit

Why:
take_03 is the only candidate where the main speaker stays stable and the full line appears to land. The raven beat is rushed, but it does not break the shot.

Ranking:
1. take_03.mp4 - WARN - Best overall; dialogue appears complete and identity is mostly stable.
2. take_01.mp4 - FAIL - The speaker's face drifts after the raven enters.
3. take_04.mp4 - FAIL - The final phrase appears cut off.
4. take_02.mp4 - FAIL - Unintended fade/reset around 00:05.2.

Issues:
- take_01.mp4 00:04.0-00:05.2 - high - identity_drift: the beard and facial structure change after the raven enters.
- take_04.mp4 00:06.8-00:08.0 - high - missing_dialogue: the final phrase does not appear to complete.
- take_02.mp4 00:05.2 - high - unintended_transition: the shot visibly resets.

Recurring pattern:
The raven action competes with the primary speaking beat and increases instability.

Repaired prompt:
Medium close-up of the same rugged Viking founder speaking directly to camera in a torchlit Viking hall. Keep his face, beard, hairline, and facial structure consistent for the entire shot. He is the only speaking character. He says exactly: "Most teams do not need another dashboard. They need to know what changed." No cuts, fades, subtitles, or scene transitions. After he finishes speaking, a raven drops a scroll beside him. Cinematic, funny, premium ad style.

Next action:
Regenerate once with this prompt. If the raven still disrupts the shot, split the raven scroll into a second clip.
```

## Example 2: First/Last Frame Transition

User:

```text
Base prompt:
Create a smooth 8-second transition from the first frame to the final frame. The camera arcs around the singer from the front to behind her on stage. Keep her outfit and hair consistent. No jump cut or fade.

Videos:
transition_a.mp4
transition_b.mp4
```

Output:

```text
Best candidate: transition_b.mp4
Decision: regenerate_once

Why:
transition_b has the stronger camera arc and preserves the singer's outfit, but it still has a visible motion stutter near the midpoint. transition_a breaks continuity with a fade, which violates the prompt more severely.

Ranking:
1. transition_b.mp4 - WARN - Strongest arc and subject continuity; midpoint stutter needs another attempt.
2. transition_a.mp4 - FAIL - Uses a fade/reset instead of a continuous camera move.

Issues:
- transition_b.mp4 00:03.6-00:04.2 - medium - temporal_jitter: the camera motion stalls and jumps slightly.
- transition_a.mp4 00:04.8 - high - unintended_transition: the image fades into a new angle rather than arcing continuously.

Recurring pattern:
The model is treating the target angle as a separate shot instead of a continuous camera move.

Repaired prompt:
Single continuous 8-second camera arc around the same singer, starting from the front-facing first frame and ending exactly on the rear stage view from the final frame. Preserve the same outfit, hair, body position, lighting, and stage placement throughout. The camera physically moves in one smooth 180-degree arc. No cuts, fades, dissolves, resets, or angle jumps.

Next action:
Regenerate once. Prefer transition_b as the reference for what worked.
```

## Example 3: Product Or Action Clip Without Dialogue

User:

```text
Base prompt:
Eight-second macro product shot of a matte black smart ring on wet stone. A hand picks it up, water beads roll across the surface, and a tiny green sensor light pulses once. Luxury tech commercial, shallow depth of field.

Videos:
ring_take_01.mp4
ring_take_02.mp4
ring_take_03.mp4
```

Output:

```text
Best candidate: ring_take_02.mp4
Decision: keep

Why:
ring_take_02 completes the core product action and keeps the ring readable. The sensor pulse is subtle, but the clip is usable and more stable than the alternatives.

Ranking:
1. ring_take_02.mp4 - PASS - Product remains stable, hand action is readable, sensor pulse appears near the end.
2. ring_take_03.mp4 - FAIL - The ring changes shape as the hand picks it up.
3. ring_take_01.mp4 - FAIL - The hand misses the ring and the sensor pulse never appears.

Issues:
- ring_take_03.mp4 00:03.0-00:04.5 - high - object_morph: the ring stretches and changes thickness during pickup.
- ring_take_01.mp4 00:05.5-00:08.0 - high - missing_action: the requested sensor pulse does not appear.

Recurring pattern:
The hand pickup is the highest-risk part of the prompt.

Repaired prompt:
Eight-second macro luxury tech commercial shot of a matte black smart ring resting on wet stone, shallow depth of field. Keep the ring's circular shape and thickness consistent throughout. A hand gently lifts the ring with minimal contact and no deformation. Water beads roll across the surface. After the ring is lifted and held steady, a tiny green sensor light pulses once. No text overlays.

Next action:
Keep ring_take_02 unless a stronger sensor pulse is required; otherwise regenerate once with the repaired prompt.
```
