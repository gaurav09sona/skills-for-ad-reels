# Director playbook

Design principles and evidence now live in `intro-dna.md`; measured CapCut
values in `capcut-recipes.md`. This file keeps user corrections, mix targets
and handoff rules. The older 22-second composition, topic table and guessed
voice-takeover settings are in `.agents/skill-archive/` as history.

## User corrections

### 2026-11-28: SCP-6820 opening rejected

The opening about a weapon still running after erasure was rejected. It
previews the experiment's reported result and turns atmosphere into an
expository puzzle. Do not reuse "The record says it worked", "So why is the
machine still running", or the retained-copy explanation as this INTRO's hook.

The desired INTRO first creates awe, menace, mystery and oppressive scale.
Test picture/music/SFX alone first; narrator silence is a valid finished
choice. Dialogue, when useful, is suggestive and performance-led, not an essay
summary or an explicit rhetorical question by default. For SCP-6820, build
anticipation up to a threshold rather than showing erasure followed by
continuing operation. A metallic chamber, red light or machine rhythm can
foreshadow intent without describing the outcome. Illustrative staging is not
canon; avoid an arbitrary monster growl in place of meaning.

### 2026-11-28: "silence" is a level, not a word

The SCP-6659 script says "complete silence" before the last line; the user
confirmed the intent was a relative drop (music pulled down, dark voice still
present). Write every hinge as levels per layer.

### Standing preferences

- Describe the imagined viewing experience in plain Vietnamese before tables.
- Two genuinely distinct options; describe both fully.
- The user does not need to re-explain the reference intros, voice takeover,
  or the Reddit 3-step workflow.

## Sound

Describe musical attributes (sparse pulse, low drone, tension without
resolution) rather than asking for imitation of a composer. A sound motif
should mean something: prefer a material-linked sound (glass tapping before
glass breaks) over a generic impact. Build the beat map from audio events
first, then lock picture to them.

Starting engineering targets, not platform mandates: speech-led final mix
around -16 to -14 LUFS integrated, true peak no higher than -1 dBTP, verified
with a meter if available. Low-frequency-only tension needs an audible
midrange layer on phone speakers. Avoid painful hiss spikes and sudden
excessive jumps except a deliberate payoff hit. Keep dialogue intelligible
when processed layers rise; check the last line especially.

## CapCut handoff

Effect names in `capcut-recipes.md` were found in the user's drafts; other
names are search candidates until verified in the installed version. Never
invent a menu path.

1. Use the main project's frame rate; give boundaries in seconds and frames.
2. Import rights-checked assets, voice takes and sound files.
3. Keep layers editable: base picture, overlays/text, voice (dry + processed
   tracks), music, SFX. Group repeated structures as compound clips.
4. Lay out audio events (ticks, hits, beat grid, phrase starts) first; cut
   picture to them. Silence and relative drops are timeline levels.
5. For stills, use restrained scale/position/rotation keyframes with meaning
   (a growing motif, a tracked composite), not a zoom on every shot.
6. Keep titles inside phone-safe margins; test at phone size.
7. Set speech first, then music/SFX around it; listen on phone speakers and
   headphones.
8. Keep an editable project; a baked export is not the source of truth.
9. After rendering, measure with `tools/intro_analysis/` and compare with the
   plan. State plainly what has not been rendered or tested.
