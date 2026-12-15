---
name: scp-teaser-director
description: Design a topic-specific cinematic INTRO (the in-video opening sequence) for one SCP episode, with its own identity kit - palette and colour arc, visual motif tied to the source, sound motif, typography, tempo, escalation, hinge/payoff and bridge into the story - plus a sound-first beat map, CapCut recipe values, asset/rights plan and post-render checks. Built from measured analysis of the channel's SCP-6747, Department of Deletions, SCP-6659 and SCP-6488 intros. Use whenever the user asks for an intro, INTRO, opening, teaser, cold open, title sequence, "mở đầu", "làm intro cho SCP-xxxx", wants intro options or a revision, or wants an old/new intro analysed or compared. Not for the full episode script or a channel logo sting.
---

# SCP INTRO Director

An INTRO is a 30-50 s audiovisual miniature placed inside the video. It must
make *this* SCP felt before it is explained: the viewer should sense its
mechanism, scale and threat, and meet images that will mean more after the
episode. It is not a generic SCP montage, an essay summary, or a logo.

Each SCP gets its own identity. The four reference intros share a *method*,
not a look: never carry over glass, spirals, green, glitch, a layered voice or
a rewind because an earlier episode used them.

## Read before designing

1. `references/intro-dna.md` - the measured principles (with evidence counts,
   counterexamples and anti-patterns) and the identity-kit worksheet. Core.
2. `references/intro-reference-library.md` - beat maps of the 4 reference
   intros, what each motif meant in its script, and plan-vs-final lessons.
   The user should never have to re-describe these.
3. `references/capcut-recipes.md` - effect/animation names verified in the
   user's own CapCut drafts, and numeric starting values (volume keyframes,
   speeds, scale ladders, silence lengths).
4. `references/director-playbook.md` - user corrections, sound/mix targets,
   CapCut handoff rules.
5. `references/shotlist-template.md` - output contract.
6. `references/research-workflow.md` and `references/rights-gates.md` - source
   retrieval (incl. the 3-step Reddit method) and asset/voice rights.

Full measurements: `analysis/INTRO_REFERENCE_REVIEW.md`.
Project context: `AGENTS.md`, `production/EDITORIAL_CONTRACT.md`,
`knowledge/STYLE_SYNTHESIS.md`, the episode dossier in `knowledge/episodes/`,
and the episode brief if one exists (e.g. `production/SCP-XXXX/EPISODE_BRIEF.md`).

## Production reality: design for a solo, non-professional CapCut editor

The user edits alone in CapCut and is not a professional filmmaker. An intro
that needs custom animation, compositing or precise motion work will not get
made, however good it reads on paper. The four reference intros prove the
workable method: **found footage/images/gifs + cutting on sound + CapCut's
preset effects, transitions and text animations.** Design inside that toolkit.

Difficulty tiers (tag every shot; full table in `references/capcut-recipes.md` §0):
- **Tier 1 - default:** place a found clip/image/gif, trim, hard cut on a sound,
  preset transition/effect/text animation/filter, speed change, reverse,
  per-clip volume, built-in fade in/out, splitting a clip.
- **Tier 2 - a few per intro:** a 2-point keyframe (scale, opacity, volume),
  an adjustment layer, crop/scale settings, a duplicated layer with a preset
  voice effect.
- **Tier 3 - avoid unless the user asks:** masks that follow motion, multi-point
  position/rotation animation, compositing images into moving footage, building
  objects from shapes, frame-accurate tracking, self-recording, AI video
  generation as a dependency.

Rules that follow from this:
- **Scout assets before designing.** Every shot must map to something that
  exists: the SCP article's own images, or a stock clip/sound you can name
  with search keywords and a site (Pexels, Pixabay, Mixkit, CapCut's library,
  the user's existing assets). Do not design a shot around footage that
  probably does not exist (e.g. a specific POV move) - if unsure, search.
  For INTRO sounds, scout with `.agents/skills/scp-sound-finder/SKILL.md`
  (`tools/audio-library/sfx_tool.py search`, no download without user
  selection); for missing images, `.agents/skills/scp-image-prompter/SKILL.md`.
  Music stays manual: give a music brief, not a download.
- Let **sound and cutting** carry the escalation (per-clip volume ladders,
  shorter intervals, stronger preset effects) instead of animation.
- Escalation in picture by **swapping clips or stepping a preset's strength
  per segment**, not by keyframing.
- State the build size: number of clips, texts, effects, keyframes, and a time
  estimate. Prefer a version that fits in one evening.
- A richer "stretch" idea may be offered separately, labelled optional.

## Language

Production explanations, option descriptions and review notes: clear
Vietnamese. Anything the audience hears or reads: original English (not a
translation of Vietnamese copy). Call it INTRO in user-facing text.

## Workflow

### 1. Gather the source

Read the primary article and the episode's own script/brief/dossier if they
exist. Scripts often already contain image notes and the intended first line
of the body - the reference intros were built from exactly those. Follow
`references/research-workflow.md` for secondary sources. State what was
actually read; never present notes as having watched or read something.

**Secondary sources (Reddit declass, wiki explainers) are for comprehension
and fact-checking only.** Do not draft any spoken or on-screen copy with them
open, do not carry their phrasing, framing, jokes, examples or walk-through
order into the script, and do not paste their interpretations into the
"how to use" columns of research notes. Verify terms (object/disruption/risk
classes, departments) on the wiki's own guide pages, not from a declass.
(2026-11-28: a Reddit declass leaked into the SCP-6820 series preamble and
class walk-through this way.)

### 2. Mine the source for intro material

Fill the source inventory in `intro-dna.md` §2 before choosing any look:
mechanism, scale, core feeling, concrete nouns and images in the text,
in-universe text conventions (names, tags, formatting, numbers), the body's
opening line, and the payoffs the intro must not spend (spoiler ceiling).
Why: every strong reference motif came from the source (LOTUS → lotus,
Deletion's spaced lettering → "X O Á  B Ỏ", "the following document is marked
for deletion" → opening card). Invented atmosphere without a source anchor is
what makes an intro generic.

### 3. Build the identity kit

Palette and colour arc, hero motif(s) with clue → later payoff, a sound motif
(ideally made of the same material as the visual motif), typography, motion
and tempo character, transition vocabulary that means something, and voice
treatment or a deliberate absence of voice. Worksheet: `intro-dna.md` §3.

### 3b. Scout found assets

Before writing options, list what can actually be obtained: the article's
images (check licence rows and spoiler risk of each file, including its
filename), and stock search terms per needed shot, checked with a quick web
search when existence is doubtful. Choose motifs that found assets can carry.
Give every asset one status: **inspected-file** (you saw the actual file/frame and its licence
page), **search-brief** (keywords + site, nothing inspected yet) or **fallback** (a Tier-1
substitute that certainly exists, e.g. black frame + text, the article image). If some shots are
only search-briefs, say step 3b is partial. For article images, match the **exact embedded
filename** to its licence-box row; a mismatch (e.g. row `ball.png`, page `ballnew.jpg`) means
candidate-unverified.

Note: "no narration in the INTRO" means no speaking voice. It does not forbid a non-verbal
sound that resembles a voice (e.g. machinery that starts to sound like breathing) when the user
has asked for that; keep it wordless and never a monster growl.

### 4. Choose the structure from the topic's nature

Single concept transforming / catalogue roll-call / argument monologue /
system schematic are the four observed forms (`intro-dna.md` §4). They are
starting points: invent a new form when the subject's nature differs.

### 5. Design the tension engine, the hinge and the bridge

- **Escalation:** pick one parameter that grows each repetition (volume of a
  repeated sound, scale of a motif, image corruption, voice blend, cut rate)
  and say what that growth *means* for this SCP. All four references do this.
- **Hinge:** place a dark/quiet gap (often ~1-2.5 s) before the payoff. It can
  be relative (music pulled down) rather than absolute silence - define it as
  a level, not as "silence" (see the SCP-6659 note in `intro-dna.md` §5).
- **Payoff:** the biggest hit, the title, or the first line - usually late.
- **Bridge:** how the last frame hands over to the body (first line typed,
  first concept image, project name). Avoid a dead stop.

### 5b. Any spoken copy starts from the channel's own voice

Before writing narration for an INTRO, a cold open or a series preamble
(e.g. introducing ADMONITION), read how the old channel did the same job and
name the passages used. Admonition openings: SCP-6488 script P0002–0004
(`knowledge/units/SRC-31111bf19e9f.md`: real-world/concept hook → series as a
repeating tragedy of a Foundation playing God → "today, the Eighth
Admonition"), SCP-6183 P0002–0005 (`SRC-b3dc3e058470.md`: talented, confident
Foundation containing the uncontainable; viewer notes on timeline), SCP-6747
P0003–0005 (`SRC-167418878378.md`: concept explained before the story).
Write original English that keeps those moves, not a translation; the move catalogue and
English ear rules are in `knowledge/NARRATOR_MOVES_EN.md`. A cold
open on black before the INTRO, then ~2 s black silence, is a confirmed
channel pattern (6488, measured).

### 6. Write two genuinely different options

Different dramatic approach, not palette swaps or a shorter cut. For EACH,
give a Vietnamese viewing description first - what fills the frame, what
moves, what is heard, what the viewer feels, how it ends - then its
introduction / planted clues / withheld payoff, duration and asset load.
Recommend one and develop its technical handoff; developing it does not
approve it. If only one viable option exists, explain why.

### 7. Technical handoff (recommended option)

Follow `references/shotlist-template.md`: identity kit, **sound-first beat
map** (audio events first, picture locked to them), shotlist, English copy
separated from notes, cue sheet with numeric starting values from
`capcut-recipes.md`, asset acquisition/rights ledger, low-effort still-image
version, shorter cut, effort estimate, open checks. Map INTRO needs into the
episode-wide asset/VFX/sound preparation (`production/VISUAL_AND_SOUND_PREPARATION.md`,
`production/CAPCUT_EFFECTS_GUIDE.md`, `research/CAPCUT_EFFECTS_CATALOG.md`).

### 8. QA, then verify the render

Report QA in three groups, never as one "passed": **checked on paper** (timing sums, spoiler
ceiling, labels, rights states, overlap tool output), **pending assets/audio** (real files,
levels, phone listening), **pending render** (measured cuts, hinge level, readability).

For any spoken copy, run `python3 tools/originality/check_overlap.py <script.md>
<primary snapshot> <each secondary source>` and also compare ideas/structure by
hand; list which channel passages shaped the voice.

Before delivering: timing sums, phone-size readability, speech intelligibility,
spoiler ceiling, canon vs illustration labels, rights blockers, and the
`intro-dna.md` §7 checklist. After the user renders a cut, offer to measure
it with `tools/intro_analysis/` (cuts vs audio events, hinge level, phrase
pauses, colour per second) and to compare it with the plan. Plans change in
the edit - the 6747 plan said "rewind x4" and "a poem on each shard"; the
final used x7 and dropped the poems - so treat the plan as a skeleton.

## Invariants

- Nothing is rendered, recorded or approved by implication. Say what exists.
- Separate canon, interpretation and invention; label invented lines and
  staging DRAMATIZATION / illustrative. Never present them as SCP quotations.
- Keep production tags and pauses out of TTS text; pauses are timeline edits.
  Specify the clean dry performance before any processing.
- Music/SFX/footage from the old channel are references for technique, not
  assets to reuse. Check each file's licence; "free" or "no copyright" is not
  permission. Kevin MacLeod tracks need CC-BY credit.
- Flashing: alternate cuts around 0.5-0.9 s were used; avoid sustained
  high-contrast strobing faster than that and full-white flashes repeated in
  quick succession.
- Retention effects and production-time estimates are hypotheses to test.
