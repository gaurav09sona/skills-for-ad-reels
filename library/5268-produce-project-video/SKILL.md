---
name: produce-project-video
description: Turn an authorized product screen recording plus a structured brief into publishable, on-brand product videos — social promos, launch teasers, feature updates, tutorials — through a draft-first pipeline with human review gates. Use this skill whenever the user wants a video for their product or project (promo, launch video, demo video, LinkedIn/social video, website hero loop, changelog or feature-update video), wants to turn a screen recording into marketing or explainer material, or asks to "make a video" from an app, repo, or recording — even if they never say the word "promo".
---

# produce-project-video

Turn an **authorized product screen recording** + a **structured brief** into a
video delivery package the user is willing to publish: fast, on-brand, and
honest — nothing in the video that the recording and the approved claims
cannot back.

## Status: pipeline landed — read this first

What exists and is validated on real recordings:

| Script | Does |
|---|---|
| `npm run probe -- <media>` | every deterministic fact about a file, plus the binding MD5 |
| `npm run edl -- proxy\|sheets\|frame\|extract` | proxy, contact-sheet passes, timestamped frames, EDL→subclips (freeze tails physical, hash-bound) |
| `npm run draft -- --manifest --edl --out` | silent draft cut, rendered and self-verified |
| `npm run final -- --manifest --edl --audio-plan --output-id --out` | narrated, ducked, loudness-mastered render per output, QC'd on the way out |
| `npm run qc -- check\|determinism` | per-output QC and render-to-render equivalence |
| `npm run validate` / `npm run smoke` | contracts hold / cheap end-to-end confidence pass |

**Still not automated — say so plainly rather than implying otherwise:**

- **TTS.** Narration audio is produced outside this skill and referenced by
  the audio plan.
- **Subtitles.** No burned-in or sidecar subtitles are produced yet;
  `render-final` refuses an output declaring `subtitles` other than `none`
  (rendering anyway would ship an output missing a declared deliverable).
  Per-output caption **language** is also manual: `outputs[].language`
  (BCP-47) records the per-output language decision, but the renderers
  currently consume caption language via `--caption-lang` — one flag per
  invocation — and do not yet select it from each output entry
  automatically.
- **Grammars other than hybrid.** `render-final` implements only
  `story.style: hybrid` and refuses `recording-cut` / `designed-scenes`
  rather than silently rendering hybrid instead.
- **Per-beat punch-ins.** The fixed drift zoom is the only automated motion;
  region zooms that make dense UI readable at feed scale are composed by
  hand (see `references/editorial-grammars.md`).

Every other step below runs.

Judgment stays with you: what to select, whether a clip shows what its label
claims, what is private, and every creative choice. The scripts do only the
deterministic half.

## Non-negotiables

1. **Sources are authorized and read-only.** Only recordings the user has
   the right to use enter the manifest; reference them in place, bound by
   `content_md5`. Never modify or re-export a source.
2. **Never invent product claims.** Narration, captions, and on-screen copy
   may only assert what appears in `project.approved_claims` or is directly
   visible in the footage. `prohibited_claims` are hard blocks. Why: a
   language model left alone will flatter the product; this rule is what
   makes the output publishable without fact-checking every word.
3. **Propose, never presume.** Editorial grammar, subtitle policy, voice,
   and music are ASKED at the appropriate surface, with a recommendation and
   a reason — never silently defaulted. Why: these choices define the video;
   a wrong guess wastes a render and the user's trust.
4. **No gate auto-passes.** Every review surface records a decision in the
   review record, bound to the hash of what was actually shown. A changed
   artifact invalidates its old approval.
5. **Privacy masks precede any render.** The first draft is already a
   leakable artifact; scan the recording and confirm masks before producing
   frames. Why: users share drafts.
6. **Never publish.** No uploads, no posts, no remotes — delivery ends at
   files on disk plus a receipt. Publishing is the user's act, always.

## The three orthogonal axes

Keep these independent in every conversation and file:

| Axis | Field | Values |
|---|---|---|
| What story | `story.kind` | open enum: `promo`, `launch-teaser`, `feature-update`, `tutorial`, `onboarding`, `pitch`, `case-study`, … |
| How presented | `story.style` | `recording-cut` — the recording's own timeline owns the timebase; `designed-scenes` — a designed timeline owns it, footage appears inside composed frames; `hybrid` — narration owns the timebase, designed bookends/containers wrap selected footage |
| What ships | `outputs[]` | per-deliverable dimensions, fps, duration, audio/subtitle policy, format, budgets |

A website hero loop or a poster is an **output**, never a kind.

## File contracts (`schema/`)

| File | Owns | Schema |
|---|---|---|
| project manifest | user intent and constraints — nothing generated | `project-manifest.schema.json` |
| EDL | the generated edit plan (incl. mask regions), bound to the source hash | `edl.schema.json` |
| audio plan | narration onsets, music ducking, loudness target | `audio-plan.schema.json` |
| review record | what was shown (path + hash), who decided what, when | `review-record.schema.json` |
| qc-report / draft-report / final-report | what a script actually measured | emitted by the scripts; no schema yet |
| delivery-receipt | **not yet defined** | — |

The manifest stays thin: if a field is not user intent, it belongs in the
EDL or a downstream artifact. Validate examples with `npm run validate`.

## Workflow (draft-first)

Six gate approvals tracked internally, experienced as **four surfaces**.
Show a result before asking for commitments; front-load only what is
irreversible or required to confirm the manifest.

### Surface 1 — Preflight (one screen, minutes not meetings)

1. Interview: what kind of video, for whom, on which platform, how long,
   which language — plus grammar and per-output subtitle policy, which the
   manifest needs before it can be confirmed (recommend with reasons; the
   user decides). **Ask whether the recording shows live usage** or a
   finished state: a completed-state walkthrough cuts into a museum tour and
   no amount of editing fixes it. Narration provider and music wait until
   Surface 2, where the user can react to something visible.
2. Confirm recording authorization; record path + `content_md5`.
3. **Source-quality check before cutting**: contact-sheet pass 1 doubles as
   this. Look for QA-workspace tells — test-project names, placeholder data,
   dev tooltips, capture artifacts, long loading voids, empty end states. If
   they are there, recommend one curated re-record now; it is cheaper than
   every downstream fix combined. Checklist: `references/qc-checklist.md`.
4. **Privacy scan** on the same sheets: credentials, personal data, names,
   anything in `privacy.forbidden_content`. Look **inside the app UI** — UUID
   headers, account chips, workspace names — not just browser chrome; the
   first live catch was an operator-believed-clean recording. Propose masks
   (regions go in the EDL, per clip); user quick-confirms.
5. Write the manifest draft; user confirms → record the decision.

### Silent rough cut (target: within 30 minutes)

Run the selection procedure (validated on real recordings twice: first on
the structured Route recording, then — as a deliberate hard-mode test — on
a raw, unchaptered 7-minute production walkthrough):

1. **Pass 1** — one frame every 4–5 s, tiled into contact sheets; map what
   happens where. Encode the source timestamp in every extracted filename.
2. **Pass 2** — ~1 fps over candidate windows; find the exact moments.
3. **Pass 3** — 2–4 fps around each chosen cut; set in/out points inside
   still holds or right as a render lands, never mid-scroll.
4. **Verify every clip**: extract a frame inside it and check it shows what
   its label claims. Mark `verification.status` accordingly. Why: validation
   found a shipped video whose hand-coded clips did not show what their
   labels claimed — mislabeling that hash checks cannot catch.
5. Write the EDL (`edl.schema.json`), bound to the recording's hash.
6. Render the silent draft with temporary caption cards: `npm run draft`.
   It re-checks the source hash, cuts the subclips, renders, and verifies
   the two facts a silent draft must get right (zero audio streams, exact
   card + clip duration) into `draft-report.json`.

Set expectations when presenting: the draft proves **selection and story**;
final pacing will shift once narration exists, because narration owns the
hybrid timebase.

### Surface 2 — Refine on the draft

1. Script/copy confirmation (cheap to change now, expensive after render).
   Copy must pass the claims rule before it is shown.
2. Ask narration provider and music source now, anchored to the visible
   draft; update the manifest (its changed hash triggers re-confirmation).
3. Voice audition: generate three short A/B/C samples with the chosen
   provider; never generate full narration before a selection is recorded.
   **TTS is still not integrated** — say so, record the provider and voice
   choices in the manifest, and generate the samples outside the skill.
4. Music: any source is acceptable **only with** a `rights_record`, and the
   record binds to bytes — `music.source.content_md5` names the authorised
   file's hash, and `render-final` refuses a bed that hashes differently.
5. Write the audio plan (`audio-plan.schema.json`): each narration file's
   onset in composition time, the music bed's gain and duck shape, and the
   loudness target the master must hit. Gains above 1 are fine — the
   renderer pre-amplifies the asset, because the engine clamps element
   volume to [0,1]. Re-time the EDL for the final here too: its `bookends`
   field (open/close card seconds, closing line) is part of the reviewed
   edit plan, so the final renders with no extra flags.

### Surface 3 — Preview

Low-resolution render with narration and music per output policy (subtitles
are not implemented yet — see Status): `npm run final` against a
preview-sized output entry (same grammar, smaller geometry — there is no
separate preview tool). Collect approval or concrete revisions; re-approvals
are required for anything whose hash changed.

### Surface 4 — Final + QC + acceptance

Render final outputs: `npm run final -- ... --output-id a,b,c` renders each
declared output at its own geometry, masters to the audio plan's loudness
target, and runs QC on every file. QC covers duration, dimensions, fps,
codec/container, audio-stream policy (silent means **no audio stream**),
loudness and true peak against the declared target, and size/bitrate budgets
when declared; `references/qc-checklist.md` says which remaining items —
transcription vs the approved script, legibility at phone size, privacy —
stay agent or human work. Repeat renders claimed equivalent must pass
`npm run qc -- determinism` (audio hash + per-frame thresholds, never a
whole-file MD5). `delivery-receipt.json` is still undefined. Record final
acceptance.

## Status model

Two vocabularies, kept distinct:

- **Six gate approvals** (each recorded in the review record, hash-bound):
  `MANIFEST_CONFIRMED, ASSETS_APPROVED, SCRIPT_APPROVED, VOICE_APPROVED,
  PREVIEW_APPROVED, HUMAN_ACCEPTED` — with `NOT_APPLICABLE` for gates a
  project skips (e.g. a silent output has no voice gate).
- **Pipeline states** (facts about artifacts, not approvals): `PLANNED,
  DRAFT_CUT, RENDERED, QC_PASSED`.

Full chain: `PLANNED → MANIFEST_CONFIRMED → ASSETS_APPROVED → DRAFT_CUT →
SCRIPT_APPROVED → VOICE_APPROVED → PREVIEW_APPROVED → RENDERED → QC_PASSED →
HUMAN_ACCEPTED`. No earlier status ever implies a later one. Report
generated, validated, rendered, QC-passed, committed, and human-accepted
states separately.

## Render engine

HyperFrames (Apache-2.0), adopted after an engine kill test, a frame-level
parity rebuild of a shipped promo, and a hard-mode gate test on a raw
recording. Do **not** build a Remotion rendering stack. The adapter
duties are implemented in `render-draft` / `render-final`: ffmpeg subclips
for play-then-freeze (no upstream out-point attribute), vendored GSAP and
font files so renders are offline-deterministic, audio as native `<audio>`
clips with a GSAP volume envelope, and loudness mastering as an ffmpeg
post-step.

Two facts that bite if forgotten: element volume is clamped to [0,1] (gains
above 1 are pre-amplified into the asset), and a bare font family name is not
reproducible across render stacks — pin `{file, opsz, letter_spacing_em}` in
`brand.typography`.

## References

- `references/editorial-grammars.md` — what each `story.style` costs, needs,
  and paces like, with measured beat lengths
- `references/qc-checklist.md` — the quality contract per output, marked
  automated / agent / human
- `references/platform-presets.md` — geometry, duration and subtitle starting
  points to offer (recommendations only — never applied silently)
