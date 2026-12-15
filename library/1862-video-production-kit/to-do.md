# Kit to-do

Forward-looking backlog only. Once an item ships — committed and reflected in
`SKILL.md` / the docs — its entry leaves this file. Git history and the recipe
catalog are the record of what's *done*; this stays a short list of what's *next*.

## Narration-sync — Increment 2: executable helper `tools/narration_align.sh` (DEFERRED)

Deferred until a 2nd, differently-shaped cue validates the approach. (Increment 1,
`references/narration-timing.md`, has shipped.)

- Input: a narration audio file + an ordered list of anchor phrases (one per beat
  boundary). Output: the `dur_i` list to paste into `build_clip.sh`.
- Wraps §3 (whisper transcription → each anchor's start time = `B_i`) and §2 (the
  offset solve) of `references/narration-timing.md`.
- Keep it a **planning helper that emits durations**, NOT a change to the required
  build path — the ASR dependency stays opt-in and core builds keep working
  whisper-free.
- Author still supplies the keyword→beat mapping (the semantic judgment); the tool
  does the timestamp-hunt + offset algebra.
- **Validate against the general case before promoting:** FlyingTigers clip01 cue0
  is the adversarial test — TWO narration files over one cue and interleaved silent
  sub-clips (split-screen finale). If the tool (or a documented two-solve
  procedure) handles that shape cleanly, promote.
