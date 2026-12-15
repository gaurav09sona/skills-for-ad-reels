# Cutting and continuity: how shots join without jump cuts

How the assembly (step 30) joins one beat's shot to the next so the film reads as one continuous story, not a string of clips. The harness applies these rules mechanically and checks them (final-cut **F17–F20**, [../../director-eye/checks/final-cut.md](../../director-eye/checks/final-cut.md)). **The fine cut stays with the person:** this gives them a coherent assembly to start from, and every cut type it chose is listed for them to change.

## Why AI films jump

Each generated clip is its own little film: it starts on its own framing, with its own camera move, and often a beat later or earlier in the action than the previous clip ended. Joined end to end, that gives:

| Problem | How it shows | Usual cause |
|---|---|---|
| **Jump cut** | Same people, same place, nearly the same framing, but they "teleport" | Two consecutive shots of one location with a small change of size or angle (under ~30°) |
| **Skipped action** | The torch dies, then the lights are already on | The cause of the next beat happens between clips |
| **Drifting timeline** | Cuts land early or late against the sound | A trim made a clip shorter than its cue-sheet slot |
| **Dead-air cut** | Picture cuts but nothing carries across | No sound bridge: ambience and music stop and restart at every cut |
| **Hard stop** | Film ends on a card where the payoff should be | A missing shot's time handed to the end card with no transition |

## Rules

1. **The cue sheet is the timeline.** Every shot fills its slot exactly. A trim (shot-doctor rung 1) may only take the clip's spare length (clip length − slot); it never shortens the slot. If the bad section is longer than the spare length, the shot goes back to shot-doctor, not into the cut.
2. **Choose the cut type from what changes between the two beats** (from the shot plan's location references and the cue sheet's scenes):

   | Between the two shots | Cut | Length |
   |---|---|---|
   | Same location, continuous action, clear change of size or angle | Hard cut | — |
   | Same location, similar framing (jump-cut risk, F17) | Short dissolve, so it reads as a moment passing | 0.4 s |
   | New location or time passes (path → hilltop) | Dissolve | 0.75 s |
   | Last shot → end card | Fade through the picture into the card | 0.75 s |

   A dissolve takes its time from the shot after it, and the end card absorbs the total, so the film length and every beat's sound stay on the cue sheet (F1).
3. **Sound carries the cut.** Music runs under cuts, never stopping and restarting at one. The next beat's ambience starts **0.3 s before** the picture cut (a J-cut), so the ear arrives first. Effects tied to an on-screen action (a click, a zip) sit on their beat and are never pre-lapped.
4. **Cause before effect.** When the next beat starts on a result (lights already on), the cause must be heard or seen across the cut: the sound of the cause (switch click, zip) is placed at the start of that beat, and the shot plan should ask for the action already in progress (states, not transitions: [../../prompt-foundations/references/universal-rules.md](../../prompt-foundations/references/universal-rules.md)).
5. **Screen direction holds.** A character exiting right enters the next shot from the left (F8). If two consecutive shots swap sides, the cut needs a neutral shot or a dissolve between them.
6. **Never end on a gap.** If the payoff shot is missing, the film fades from the last shot into the end card, and the missing payoff is reported to the person: the story is incomplete until it is regenerated or rewritten.

## How the harness measures a jump cut (F17)

At each hard cut it compares the last frame of the outgoing shot with the first frame of the incoming one: both scaled to 64×36 greyscale, Pearson correlation of the pixels. Same location and correlation **≥ 0.6** *(tune)* means the framing barely changed: a jump cut. The repair is the short dissolve above (free); if the person wants a hard cut there, they change it in the fine cut.

## Recorded example (stargazing, 2 Dec 2026)

- Shot 02-01 was trimmed 0.5 s for an artefact, but the clip had only 0.06 s spare: the slot shrank to 4.56 s, and every later cut landed early. Rule 1 now caps the trim.
- 03-01 (path) → 04-01 (hilltop) changes place and time: a 0.75 s dissolve.
- 05-01 (the hand-hold payoff) was refused by the provider: the film faded from 04-01 into the end card, and the missing payoff was reported.
