# Mode: video-production

Turn an approved creative concept into a package a generation workflow can run verbatim, and prove before anyone spends anything that the package still contains the ad. Output is `production-package`.

This mode prepares and approves. It never generates: no model is called, no credit is spent, no asset is produced here. The approved package is handed to a separate generation workflow that holds its own credentials and its own confirmations.

## Contents

- The failure this mode exists to prevent
- The sequence
- What makes a prompt an advertisement
- Writing the prompt
- The craft rubric
- Proving projection
- Sound-off and the overlay plan
- Locking the product: verifiable, and with an end state
- Nouns the model can render
- Readable words and where they come from
- References, tokens and locks
- The provider adapter
- Batch purpose, pilots and spend
- Pre-generation readiness
- What to show the user
- Handing off

## The failure this mode exists to prevent

A strategy names distinct hooks, scenarios, proof mechanisms, sound-off comprehension and a call to action. Then the prompts get written, and every one of them collapses into the same shape: a camera move onto the product, hands adjusting it, a stable hero shot, and a line of catalogue narration describing what the viewer can already see. Text is switched off because the model renders it badly, so nothing is readable with the sound off. No hook, no tension, no proof, no offer decision, no call to action. A technical and fidelity review then passes the files, and the pass gets read as approval.

Every element of that failure is a gap between the approved plan and the literal prompt. This mode closes the gap structurally rather than by reminding anyone to be careful.

## The sequence

The stages run in order and none may be skipped:

**paired-history review → approved concept → reference grammar → script → storyboard → adapter and exact client request → pre-generation QA → exact-package human approval → generation handoff.**

The original production spine remains unskippable inside that expanded sequence: **approved concept → script → storyboard → adapter → pre-generation QA → human approval → generation handoff**. History, reference grammar, exact-client-request binding, honest provider readback and exact-hash approval strengthen those stages; they do not replace or reorder them.

A stage cannot be complete while an earlier one is not, and the package cannot reach `approved_for_generation` until the complete chain has passed. A concept that has not been approved cannot found a package; if the strategy work has not produced one, go back to `strategy-and-concepts.md` and produce it, because everything below inherits from it. The ordered `stage_gates` remain a summary; instruction audit, retrospective and execution fields are additional hard gates, not optional notes. The authoritative contract version is the one in `assets/contracts-manifest.json`. Read `execution-and-retrospective-gates.md` before any paid handoff.

The script comes before the storyboard because timing decisions made in shot language tend to lose the argument the script was making. The storyboard comes before the adapter because the model and its settings must fit the film, not the other way round.

## What makes a prompt an advertisement

Most weak video prompts are not badly written. They are written about the wrong thing. They describe an object and a camera, when the job is to describe an event that changes what a viewer believes. Decide the advertising work first; the camera language is downstream of it and takes a few seconds to add once the work is settled.

**Start from the audience moment, not the product.** Who is this person, what were they doing a second before the ad appeared, and what irritation or want is already live in them? A prompt that opens on the product asks the viewer to care about an object. A prompt that opens on their situation asks them to recognise themselves, which is a much easier thing to say yes to.

**Write a cause and an effect, not a state.** Generative video renders states beautifully and drifts through them aimlessly. Give it a causal chain: something is wrong, someone does a specific thing, the wrongness resolves visibly. The model then has a reason for the frame to change, and the viewer has a reason to keep watching.

**Make the product the proof, not the subject.** The product earns its place by being the mechanism that resolves the tension. If you can remove the product from the scene and the scene still makes sense, the product is decoration and the ad has no argument.

**The shape that works**, roughly in this order: an opening event that interrupts; the tension made concrete; the product revealed as the answer; the proof performed on camera rather than asserted; the payoff, emotional and rational; and a decision - the call to action, and the offer if there is one. Not every ad needs every beat, but a direct-response ad that skips the opening event or the decision is not finished.

### The anti-pattern

There is one failure shape that appears again and again, and it is worth naming so it can be recognised in a draft:

> Slow push-in on the product against a clean background. Hands enter frame and adjust it. The camera settles on a stable hero shot. Calm voiceover describes what the product is and where things go.

Every part of that is a symptom. The push-in is a camera move standing in for an idea. The hands are motion standing in for action. The hero shot is a product photograph with a longer duration. And the narration is catalogue copy: it describes what is already visible, so it adds nothing a muted viewer would miss and nothing a watching viewer did not already know.

If several prompts in a batch converge on this shape, the problem is not the prompts. The concept work never produced distinct arguments, and generation is being asked to invent them.

**Catalogue narration** is the audio version of the same failure. If a line can be deleted without the viewer losing anything, it was describing the picture. Spoken copy earns its place by doing something the picture cannot: naming the objection, raising the tension, delivering the proof, or asking for the decision. Write it in the language of the target market, natively, at the rhythm a person actually speaks - not as a translated sentence read aloud.

**Every shot needs a commercial purpose and a change of state.** For each shot, be able to say what job it does for the argument and what is different at the end of it than at the start. A shot that only shows the product again from a different angle is a shot that can be cut.

## Writing the prompt

The package carries **the literal prompt**, not a description of one. Downstream may not summarise, paraphrase, shorten or improve it; that is what `transformation_policy` records. Where the provider offers its own prompt rewriting, it is explicitly disabled, or explicitly approved by a named person at a recorded time. The declared choice must also appear as the same explicit boolean in the serialized provider parameters. A missing control is not the same as disabled, because a provider default can change. An automatic rewrite between approval and generation makes the approved prompt a suggestion.

Write the prompt in labelled sections rather than as one paragraph, and let it run as long as the scene genuinely needs. The section vocabulary the contract accepts covers global style, scene, characters, location, first-frame blocking, per-shot description with explicit cuts, optics and camera, physics, lighting, audio and negatives. Verify the provider's current guidance on structure and section naming at runtime, per `runtime-source-registry.md`; treat length advice, parameter names and capability claims as things to check rather than things to remember.

`rendered_prompt` is a deterministic function of the blocks under a fixed render rule, and the validator recomputes it. If the two disagree, someone edited the prose without editing the blocks, and the thing that would run is not the thing that was reviewed. `prompt_instruction_audit` independently accounts for every block by identifier and hash, records its purpose, and resolves any instruction-like text inherited from an untrusted source. Every quoted copy span inside the prompt must resolve to a declared copy line and its claim treatment; unaccounted speech or on-screen copy fails.

Two habits keep prompts from collapsing into the catalogue pattern. Write the first-frame blocking as an event, not a state - something happens in the opening moment, and the viewer is inside a situation before the product exists. And write each shot as a separate block with its cut declared, so the film has a structure the model can follow rather than one continuous drift toward a hero shot.

### From weak to strong

A weak prompt, in full:

> Slow cinematic push-in on a wall-mounted drying rack in a bright room. Hands adjust the arms. Camera settles on the product. Voiceover: "Our rack folds flat and saves space in your home."

Nothing there interrupts, nothing is at stake, the proof is asserted in the voiceover rather than shown, the narration describes the visible, and there is no decision to make. It will render cleanly and sell nothing.

The same idea, doing the work:

> **FIRST FRAME BLOCKING:** Open mid-action on a person turning sideways to squeeze past a floor airer in a narrow hallway; their shoulder catches a towel and it drops.
> **SHOT S1 [0.0-4.0s]:** Handheld, chest height. They look into the lens, still wedged in the gap.
> **SHOT S2 [4.0-10.0s]:** Cut. Locked wide. They fold the arms of @product_main flat to the wall and walk straight through the cleared hallway without turning.
> **SHOT S3 [10.0-15.0s]:** Cut. Close on @product_detail, a hand tightening the fixing, template card still taped to the wall.
> **AUDIO:** To camera, dry room tone, no music. "You screwed a rack to the wall and the floor is still full." / "This one folds flat when the laundry comes down." / "Solid wall, one session, template in the box."

Same product, same runtime. The difference is that the second one has an event, a tension, a demonstrated mechanism and a reason to act, and each spoken line advances the argument instead of narrating the frame.

## The craft rubric

Run this by hand before the package goes to pre-generation QA. The contract enforces structure; only a person can judge whether the thing is any good.

- **Opening.** Does something happen in the first moment, or does the camera merely move? Would this stop a muted scroll?
- **Tension.** Is there something wrong that the viewer recognises, established before the product appears?
- **Mechanism.** Is the product shown resolving the tension, or described as resolving it?
- **Shot economy.** Does every shot change the state? Can any shot be cut without loss?
- **Spoken copy.** Delete each line in turn - is anything lost? Does it sound like a person in the target market, or like a translated caption?
- **Sound off.** With audio muted, does the proposition survive, and is the decision still askable?
- **Decision.** Is there a call to action, and an offer decision that was made rather than forgotten?
- **Distinctness.** If this ran beside the other variants, would a viewer notice a different idea, or the same film with different framing?
- **Fidelity.** Could the model plausibly render this without inventing components, drifting geometry or altering a logo?

A draft that fails the opening, mechanism or decision questions is not ready for any of the structural checks; fix the argument before spending validator time on the shape.

This rubric is not advisory. It is a contract gate: `pre_generation_qa.commercial_craft_review` records a person's verdict, with their name, the time they reviewed and what they actually judged, and a package cannot be approved for generation without a pass. The validator deliberately does not attempt this judgement - it can confirm a hook is present and bound, and it cannot tell you whether the hook is any good. That is the gate that stops a structurally perfect, commercially empty prompt from reaching production.

## Proving projection

Every element the approved concept requires must be shown to arrive somewhere concrete. A boolean saying it was carried is self-attestation and proves nothing.

The `projection_map` names, for each required element, whether it is realised in a prompt block, in a named post-production task, or in a platform field, and quotes the exact text that carries it. The validator checks that the quote literally occurs in the referenced block or task. A quote that reads like the plan rather than the prompt fails, which is the point: it is the difference between intending a hook and writing one.

Anything the concept requires and the package does not realise is a blocking defect, not a note. If an element genuinely should be dropped, drop it in the concept first, with the reasoning, and let the package inherit a smaller set of requirements.

## Sound-off and the overlay plan

Sound-off comprehension and a ban on generated text are not compatible on their own. When comprehension without audio is required and the model will not render text, the readable words must exist as a post-production overlay task with a named owner and the actual lines - not as an intention to add captions later.

Spoken lines, generated on-screen lines and overlay lines are all addressable records, each with its own identifier, its claim status and its ledger references. A line that carries a factual, comparative, outcome, offer or social-proof statement traces to an approved or conditional ledger entry exactly as ad copy does; the audio track is not a place where claim discipline relaxes. A line marked as generated must literally appear in the rendered prompt, and a line marked for post-production must be referenced by a real task.

## Locking the product: verifiable, and with an end state

Adjectives do not survive generation and cannot be checked afterwards. "Premium", "minimal" and
"sleek" constrain nothing and give a reviewer nothing to compare two renders against. Verifiable
attributes do.

Write the product lock as **verifiable attributes** - each one something a reviewer can hold a frame
against and settle. Counts are the clearest kind: how many arms, how many tiers, how many fixing
points. But a finish, a mount type, a material or a dimension is equally checkable without being
countable, and the contract records the kind alongside the attribute for exactly that reason.

Each lock cites the product truth it comes from and carries the exact text from the prompt that
carries it, and the validator confirms that text is really in the rendered prompt. **There is no
required number of locks.** A product with two true attributes and nothing else to say about it
validates; a made-up third lock would be worse than the two real ones.

What is required instead is honesty about applicability. `countable_attributes` names which countable
attributes actually apply to this product, and every one of them must be represented by a lock -
naming `tier_count` and then not locking it is the gap that matters, not the total. Where a product
genuinely has nothing to count, say `none_applicable` with a named reviewer, the time and the
reasoning, and let the identity and continuity locks carry the weight; those cannot then be empty,
and no lock may still be of countable kind - otherwise the declaration would just be a way around
the coverage check.

Then state the **end state**. Geometry keeps the object right; the end state keeps the film's
continuity right by saying what the final frames must show. This is a production requirement, not a
marketing promise: product-only footage with no benefit narrative still has an end state, and the
contract asks what must be on screen rather than what the ad claims. Where an ad does make a promise,
this is what stops the closing frames from restoring the state it said it removed.

## Nouns the model can render

Every physical object named in a **spoken line** or a **scene direction** is something the model may
try to render. If the script says a word and the product is not that thing, the generator is free to
make the product into it.

So each such noun resolves one of two ways: it is part of the approved product truth, or it is
explicitly excluded in the prompt. The exclusion has to be written in a prompt block and quoted, not
merely intended - an exclusion that lives in the plan constrains nothing.

This is scoped deliberately. It covers spoken lines and scene directions, and not post-production
overlay copy: words added in the edit cannot reshape a generated object, so a blanket ban on nouns
shared between copy and product would restrict the wrong thing. And a noun that names the product's
own genuine form is not a hazard - resolve it to the product truth and move on.

The validator checks that every row you declare is real and resolved. `object_noun_coverage` names
who read the script, when, how, and exactly which spoken lines and scene directions they read, and
it must account for every one the package contains - including in a silent film, because scene
directions exist whether or not anyone speaks. Each source carries the explicit literal noun list,
not only a count. The count, list and addressable audit rows must agree exactly after normalization.
Zero is a valid result only when the reviewed source's noun list is truly empty. This does not make
noun extraction automatic or infallible; it turns an omission into an attributable, falsifiable
human completeness assertion rather than an invisible pass.

## Readable words and where they come from

Hook copy, captions, the offer and the call to action default to post-production. That is not a
verdict on any model's typography - it is where the burden of proof sits, and it is scoped per
provider and per model, never generalised across generators.

To ask the generator for readable text instead, verify that model's text capability at runtime,
record the source and time, name an approver, and record text rendering as permitted in the adapter.
Otherwise the package writes the literal no-readable-text instruction into a prompt block, names
that block, and carries the actual overlay lines with a post-production task and a named owner. A
call to action cannot be placed on screen in a package that is not generating text.

The post-production route carries **no capability verification at all** - it proves its decision
through the suppression block and the owned overlay tasks, and there is nothing to research about a
capability nobody is using. A verification is validated if one is supplied; it is never demanded of
a package that is not generating text.

`generated-video-integrity.md` covers what happens to those decisions after the render exists.

## References, tokens and locks

Each reference carries a prompt token, a role - product, product detail, creator, location, style, logo, prop - and its media binding. Every token used in the prompt or in a shot must resolve to a bound reference; an unresolved token is a prompt that will improvise the thing you most needed to control.

Product truths, identity and continuity are locked explicitly. Generative video invents components, drifts geometry, alters logos and changes a person's face between shots, and these locks are what the fidelity review is later checked against.

**There is no correct number of references.** A fixed minimum has been asserted and does not hold: one still and two identical stills have both produced identity failures, and a count is not a control. What settles it is a single pilot against the exact model that will run, which is what `reference_sufficiency` records - proven, or not yet, with the basis either way.

The same applies to any dedicated identity channel the platform exposes. Use it where it was **verified active for that exact model at runtime**; where it was not, record why not and rely on the bound references and the written locks. A channel nobody has verified is not an identity control, and requiring one would be requiring a ritual.

## The provider adapter

The adapter records the platform, the model, the settings and where each of those was verified. Model names, roles, parameter names, accepted values, limits and prices are volatile: they are read at runtime and stamped with their source and retrieval time, never carried from memory or from a previous package. The contract stores recursive JSON provider parameters as typed name-value records so a changed parameter set does not require a schema change. `provider_wrapper` says whether a reviewed wrapper exists for this provider; a generic package schema is not proof that an executor can safely call it.

`exact_client_request` records the complete reproducible request: prompt, model, media bindings, provider parameters, logical argument vector and digest. The prompt is only one field inside that request. `provider_effective_readback` is separate: it may only claim `captured` when the provider exposes evidence; otherwise it remains `unavailable` and carries hidden transformation risk as `unknown`. Adapter intent without the exact client request is not approval, and an unavailable readback must never be invented. A provider's conceptual labels and its serialized CLI flags may differ; record the reviewed mapping instead of assuming equal names.

The storyboard and the settings must agree. A film with cuts cannot be produced by a configuration that forbids cuts or renders a single continuous shot, and a package that asks for both is rejected rather than reconciled quietly at generation time.

## Batch purpose, pilots and spend

State why a batch exists, because the answer changes what a valid batch looks like.

**Production diversity** means the variants exist to cover different ideas. No two may repeat every axis, and each names the axis it moves and what a win on it would teach. There is no minimum number of axes that must vary; a set can be legitimately narrow.

Each axis is classed as **concept** or **cosmetic**, and the distinction decides whether a batch is really diverse. A different scenario, objection, mechanism or proof is a different idea. A different presenter, room, outfit, camera language or cut rhythm is the same idea shot again. Two variants that differ only on cosmetic axes are one concept with a wardrobe change, and the axis a variant claims to move has to be a concept axis - otherwise a win teaches nothing that transfers.

**Controlled experiment** means the batch is a test. It references its preregistered plan, names the variable under test, and varies exactly that and nothing else. This is the same one-variable discipline as `experiment-and-learning.md`, and the two must not be confused: a diverse batch is not an experiment, and an experiment is not a place to smuggle in extra creative differences.

Before anything external runs: one pilot, never a batch. Automatic retry and automatic model substitution are both forbidden, because both convert a failure into spending without a human deciding anything. The cost gate records an approved maximum, the unit cost as verified at runtime with its source and time, the intended batch size, and a stopping rule. An approved maximum on its own is not proof of the current price.

## Pre-generation readiness

Readiness is a set of checks with results, not a stage label someone marks complete, and it carries the human craft verdict alongside the machine ones: concept projection, claim traceability, prompt-to-storyboard consistency, the sound-off plan, references and rights and fidelity, runtime model and settings, the cost and pilot gate, and human approval. Every one must pass before the package can be approved for generation, and a failed check carries its remedy.

## What to show the user

The package is a large structured record. Do not paste it into the conversation. Show the parts a person actually reviews, and offer the rest as a file:

- the **exact rendered prompt**, verbatim, because that is the thing that will run;
- the **timecoded shot list**, so the timing can be argued with;
- the **active variant**, named, with the note that any other variant needs its own package and its own prompt;
- a short **projection summary**: which required element landed in which block or task;
- the **gates**: model and settings verification state, unit cost and limit, pilot count, and what is still needed for approval.
- the **execution binding**: the exact client request and its digest, the declared provider CLI version, serialized media roles and parameters, the candidate package hash, and the fact that any change invalidates approval.

Where the provider exposes no effective-payload preview, show the readback honestly as
`unavailable` with the rewrite risk `unknown`, and say that the exact client request is what was
verified. Do not present an uncaptured readback as an effective prompt, and do not imply a
semantic diff was performed when nothing was read back.

The proof hold carries three separate claims under deterministic labels - `CAMERA_LOCK:`,
`OBJECT_STILLNESS:` and `VISIBLE_OUTCOME:` - inside its own timed line, and its declared minimum
duration is scoped to this package's exact model and to a digest of its adapter settings. Free
text is not a scope.

Every timed beat the package accounts for - the hook, each inventory state, each transfer, each
activity and the proof hold - must appear in the literal prompt as a canonical sub-timecode line
inside the shot block that owns it. The wrapper sends the rendered prompt as the prompt field of
the complete approved request, together with the bound model, media roles and parameters. A beat
recorded only in the surrounding package is not part of the prompt the model receives. Counts
travel as digits in that instruction, not only as JSON fields beside it. The converse also holds:
every canonical sub-timecode written into a shot block must be bound to one of those structured
beats, and no marker may be duplicated or buried inside prose. Literal quantities, objects and
locations use Unicode-aware whole-token boundaries; a fragment of a longer number or identifier
is not evidence. Mechanism and state-reference bindings quote the complete evidence of their own
stable row rather than a convenient fragment from the same block.

Then offer the full contract payload as a file or artifact the caller can save and validate, rather than as conversation text. A reviewer who cannot see the prompt without scrolling through a wall of JSON will not review the prompt.

## Handing off

The approved package goes to the separate generation workflow only with a matching
`generation-handoff` receipt, and that workflow has exactly one way to spend: the bundled
executor. `scripts/higgsfield_executor.py preview` renders the exact argument vector the package
derives, touching no network and reserving nothing, so a person can read the command that will
actually run. `scripts/higgsfield_executor.py execute` then verifies the receipt, re-derives that
vector, requires the exact tested Higgsfield CLI surface (`1.1.23`), and validates the same
payload through the provider's non-creating `generate cost` command and refuses an estimate above
the package's approved maximum. Only then does it reserve
the single paid job in a fixed ledger and run the create vector
with no shell - all in one process, so no unreviewed command can be substituted in between. There
is no separate reserve step and no flag for the prompt, model, parameters, media or ledger. The
workflow may run the prompt as given, once, at the approved settings, and must then stop. It may
not rewrite, substitute, retry, expand the batch or reinterpret a plan approval as approval of a
new package hash.

What comes back is reviewed under `asset-and-policy-qa.md`, where the technical, fidelity, claim and commercial scopes are separate and a technical pass is never an acceptance.
