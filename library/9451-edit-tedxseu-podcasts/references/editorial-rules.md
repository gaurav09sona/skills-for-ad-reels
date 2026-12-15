# Editorial Rules

## Core Standard

The finished episode should feel like a carefully shaped conversation, not a transcript with every removable word deleted.

## Hosts and Interviewers

Tighten host material when it contains:

- abandoned starts
- repeated framing
- filler with no semantic or emotional function
- long thinking gaps that make the question drag
- several hosts confirming the same point
- logistics that listeners do not need

Keep:

- concise context the guest relies on
- questions that establish stakes
- useful follow-ups
- authentic reactions that improve the relationship in the room

Do not rewrite a host's intended meaning through aggressive cutting.

## Guests

Preserve:

- distinctive cadence and personality
- meaningful hesitation
- laughter and emotion
- complete examples
- setup, event, and reflection in personal stories
- useful interaction and overlap

Tighten only when repetition, digression, or verbal repair clearly blocks the listener's understanding.

## Continuity

Prefer one broad continuous range over many small clips when editing:

- creative process
- rehearsal or collaboration
- live music or writing demonstrations
- personal growth
- difficult decisions or emotional stories

Remove device searches, software setup, off-mic logistics, and unrelated interruptions while keeping the creative action itself intact.

Do not move a quote if the new order creates a misleading cause-and-effect relationship.

## Cut Shape

- Internal spoken cut fade: usually `20-80 ms`
- Natural gap after a cut: usually `80-250 ms`
- Chapter sting: usually `0.5-2 seconds`
- Music fade: usually `1-4 seconds`
- Outro tail: usually `6-10 seconds`

Avoid one- or two-second crossfades between spoken sentences. They create unintended double speech.

## Cold Open

Use multiple quotes totaling roughly one minute. The montage should establish the guest, central tension, creative specificity, and a reason to continue listening.

The BGM may begin quietly, reduce under speech, and recover in gaps. Music must support the montage rather than make it feel like a promotional trailer.

## Sensitive Exclusions

Represent every explicit exclusion as source file plus source range:

```json
{
  "source": "recording_02.wav",
  "source_in": 1820.4,
  "source_out": 1888.2,
  "reason": "Guest requested removal"
}
```

Run validation against exclusions before each render. A prose reminder is not sufficient.

## Version Discipline

- Keep accepted audio treatment stable while testing editorial changes.
- Branch from the accepted version when trying more aggressive denoise or pacing.
- Every version must explain what changed and why.
- Never silently replace a previously approved file.

