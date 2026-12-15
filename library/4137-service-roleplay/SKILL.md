---
name: "service-roleplay"
description: "Service Roleplay turns a draft journey map or concept to dramatise into storyboard output during the prototyping phase; needs Critic sign-off before the artifact is final."
phase: "prototyping"
owner: "prototyper"
provenance: ["01-this-is-service-design-doing ch.06","18-universal-methods-of-design ch.03"]
inputs: ["artifact"]
input_contract: [{"kind":"artifact","min":1,"note":"a draft journey map or concept to dramatise","artifact_kinds":["journey-map","concept-set"]}]
output: "storyboard"
review_gate: "critic"
handoff: {"to":"prototyper","artifactKind":"storyboard","condition":"After the critic review passes, hand the storyboard to prototyper with its evidence and provenance intact."}
human_checkpoints: ["scope-confirmation","handoff-approval"]
manifest_source: "suite/packages/knowledge/data/methods/service-roleplay.json"
manifest_shipped: false
---

# Skill: Service Roleplay

> Generated deterministically from the method manifest `service-roleplay.json` (machine form).
> Edit the manifest or the generator; never edit this file by hand.

## Manifest

The canonical manifest is `suite/packages/knowledge/data/methods/service-roleplay.json`. The source tree keeps a reference copy for compiler checks, but host packs ship this skill projection without the manifest reference until Phase 3; this file's frontmatter therefore declares `manifest_shipped: false`.

## When to use

Service Roleplay turns a draft journey map or concept to dramatise into storyboard output during the prototyping phase; needs Critic sign-off before the artifact is final.

## Method contract

- **Owner:** Prototyper
- **Method phase:** prototyping
- **Output:** `storyboard`
- **Review gate:** Critic
- **Evidence traceability:** optional
- **Provenance:** required

This skill is a projection of the machine manifest. The manifest is the
authoritative contract for inputs, acceptance, evidence, review and handoff;
this SOP makes those constraints executable by a host agent.

## Provenance

- 01-this-is-service-design-doing (chapter 06)
- 18-universal-methods-of-design (chapter 03)

## Phase

prototyping

## Inputs

- **artifact** (min 1) — a draft journey map or concept to dramatise; artifact kinds: `journey-map`, `concept-set`

## Output

- Artifact kind: `storyboard`

## SOP

### Inputs and preconditions

- **artifact** (min 1) — a draft journey map or concept to dramatise; artifact kinds: `journey-map`, `concept-set`

Before starting, confirm that each required input exists in the project store,
that evidence references are resolvable, and that the human designer has
approved the checkpoint below. Missing evidence is a surfaced gap, never an
invitation to invent.

### Procedure

1. **Ideator** — Assign roles (customer, frontline staff, system) and write the scene each actor performs, including what breaks.
1. **Mapper** — Capture each performed scene as a frame with the emotion the actors expressed in character.
1. **Critic** **[gate: critic veto]** — Reject any frame whose emotion was asserted rather than observed during the roleplay.

After the procedure, run every acceptance rule and record the result with the
artifact. Do not hand-draw Mermaid or silently replace a failed step with a
different method.

## Acceptance (machine-checked on write)

- At least 4 nodes
- Field "scene" must be non-empty
- Field "emotion" must be non-empty

## Canonical tools

- `sd_method_run` — fetch the manifest and preflight its declared inputs; it does not replace the method SOP.
- `sd_evidence_add` / `sd_evidence_import` — capture declared evidence inputs when applicable.
- `sd_artifact_write` — persist the declared output and machine-check its acceptance rules.
- `sd_review` — record the Critic pass or veto when the manifest declares a critic review gate.
- `sd_factcheck` — replay deterministic checks before a phase gate.
- `sd_orchestration_handoff` — persist the declared typed handoff condition.

## Evidence rules

- Traceability: optional
- Provenance: required — retain every source ref from the manifest on the artifact and handoff.
- Referential integrity: every cited evidence ref must resolve in the project register (absolute, store-enforced).

## Gate

**Review gate:** Critic. This artifact is final-eligible only after that role's verdict (recorded as a review-veto-log artifact) with evidence-cited rows.

## Handoff

- **Recipient:** Prototyper
- **Artifact:** `storyboard`
- **Condition:** After the critic review passes, hand the storyboard to prototyper with its evidence and provenance intact.

## Human checkpoints

- **before-run** — Confirm the scope, inputs, consent and intended decision for Service Roleplay before running this method. (authority: human-designer)
- **before-handoff** — Approve the evidence-backed storyboard and its open gaps before handing it to prototyper. (authority: human-designer)

## Failure and recovery

- If a required input or human checkpoint is unavailable, stop, name the missing input or decision, and ask the human designer; do not substitute an invented input.
- If an acceptance rule fails, persist the result as draft with the check report, repair the named rule, and rerun the method before requesting review.
- If the Critic vetoes the artifact, keep it as draft, apply the evidence-cited fix rows, and request a new Critic verdict; a veto is never silently overridden.
- If a tool or host capability is unavailable, report the unsupported capability and use only the tools named by the canonical runtime surface.

## Human flags

- If evidence for a step is missing, stop and ask — do not invent.
- Mark anything unverifiable `[unverified]`.
