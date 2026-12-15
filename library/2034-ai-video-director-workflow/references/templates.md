# V2 templates

## Contents

1. Project manifest
2. Invariant registry
3. Master timeline
4. Production card
5. Review ledger
6. Change record
7. Delivery checklist

## Project manifest

```json
{
  "project": {
    "title": "",
    "premise": "",
    "audience_promise": "",
    "target_duration_sec": 60,
    "aspect_ratio": "16:9",
    "ending": ""
  },
  "invariants": [],
  "gates": {
    "G0": {"status": "not_started", "artifacts": [], "blockers": []},
    "G1": {"status": "not_started", "artifacts": [], "blockers": []},
    "G2": {"status": "not_started", "artifacts": [], "blockers": []},
    "G3": {"status": "not_started", "artifacts": [], "blockers": []},
    "G4": {"status": "not_started", "artifacts": [], "blockers": []},
    "G5": {"status": "not_started", "artifacts": [], "blockers": []},
    "G6": {"status": "not_started", "artifacts": [], "blockers": []},
    "G7": {"status": "not_started", "artifacts": [], "blockers": []},
    "G8": {"status": "not_started", "artifacts": [], "blockers": []},
    "G9": {"status": "not_started", "artifacts": [], "blockers": []}
  },
  "shots": [],
  "changes": [],
  "delivery": {}
}
```

Allowed gate statuses: `not_started`, `in_progress`, `conditional`, `pass`, `fail`.

## Invariant registry

For each invariant record:

- ID: `INV-001`
- Category: character / sensory / world / geometry / camera / sound / text / ending / prohibition
- Rule: one testable sentence
- Reason: story function
- Applies to: project, sequence, scene, character, or shot IDs
- Failure examples
- Verification method
- Lock level: hard / soft

Write observable rules. Prefer “the blind protagonist turns toward the sound source without precise visual fixation” over “act blind naturally.”

## Master timeline

For each row record:

- sequence and shot ID;
- planned duration and cumulative timecode;
- narrative function;
- start state, primary event, and end state;
- camera/framing;
- visual asset IDs;
- dialogue with read duration;
- ambience, effects, score, and silence;
- transition in/out;
- risk class;
- production method;
- status.

## Production card

```text
Shot ID / version:
Narrative purpose:
Duration:
Dependencies:
Approved asset IDs:

GLOBAL LOCK
- identity and character invariants
- scene geometry and screen direction
- visual/sound grammar
- text policy
- forbidden changes

SHOT VARIABLES
- exact opening frame/state
- one primary subject action
- one camera intention
- performance and gaze/sound-facing behavior
- environmental motion
- exact closing frame/state
- transition
- audio/dialogue plan

ACCEPT
- observable success conditions

REJECT
- identity drift
- geometry/axis drift
- prohibited portrayal
- extra action/effects/text
- unusable first or last frame

OUTPUT
- filename
- tool/model/settings
- source references
- review owner and status
```

## Review ledger

Score each take from 0–2:

- narrative accuracy;
- identity/invariant compliance;
- performance;
- prop and geometry continuity;
- camera and motion;
- visual artifacts;
- sound/dialogue editability;
- transition handles;
- overall selection.

Record verdict: `selected`, `backup`, `rejected`, or `post_fix`. Add one dominant failure reason, not a vague paragraph.

## Change record

```text
Change ID:
Date:
Requested change:
Reason:
Earliest affected gate:
Affected invariants:
Affected assets/shots/edits:
Decision:
Revalidation required:
Revalidation result:
```

## Delivery checklist

- Master filename and checksum
- Duration, dimensions, frame rate, codec, bitrate
- Audio channels, sample rate, loudness, peak
- Subtitle language, timing, spelling, safe area
- Title/logo/credits
- Black-frame, flash, freeze, corruption, and playback check
- Rights for music, voice, fonts, images, footage, and model outputs
- Tool/model versions and AI-use disclosure
- Prompt and iteration examples
- Asset/material list
- Project manifest and production statistics

