# Paid-generation and retrospective gates

Read this reference for any credit-consuming commercial-video handoff, any package built from
past generated assets, and any review whose output could be called ready, accepted or placeable.
It applies to every provider. Provider names, parameters, capabilities and prices remain runtime
facts.

## What this gate prevents

A well-written plan can still collapse into a generic product demo. A provider can rewrite the
prompt, serialize two references into the wrong media role, disable the cut mechanism the
storyboard relies on, or return a technically clean asset whose commercial idea never appeared.
An editor can add captions and a CTA to that asset without creating the missing tension, proof or
payoff. A later reviewer can then mistake file quality for ad quality.

The prevention is a chain of evidence, not another prose template:

1. paired historical learning when it exists;
2. reference-grammar decomposition;
3. feasible speech and action;
4. the literal package the provider will run;
5. exact-package user approval bound to a hash;
6. a validator receipt bound to the same hash;
7. one paid pilot and a mandatory stop;
8. raw-core, final-master and user review that post-production cannot override.

## Historical paired learning

When the advertiser has prior prompt, output or placement evidence, review it before writing a new
package. Do not select a fixed number of favourites. Cover the axes in
`historical_learning_review`: format, product family, model, time period, successful and failed
outputs, and performance-bound and unbound assets.

Each finding records both a strength and a defect where either exists. A polished past output is
not a good example by default, and an ad with spend is not a performance winner by default. Keep
visual craft, commercial craft and observational platform results separate.

If no paired corpus exists, record `not_available` and why. Never manufacture a historical review
to satisfy the contract.

## External references are typed evidence

Every reference takes one role:

- `product_truth` controls physical identity;
- `style_grammar` contributes reusable creative grammar;
- `performance_evidence` contributes a result only when that result has its own evidence;
- `negative_example` records what must not be repeated.

A style reference is decomposed across opening event, creator POV, performance or emotion,
transition, proof, payoff, CTA, capture aesthetic and audio grammar. Every element is either quoted
from a real prompt or post-production target, mapped to a real platform field, or recorded as a
deliberate departure with a reason and named approver. Product facts and claims must not be copied
from a style reference.

Audit the complete state of every supplied reference: props, loaded or empty state, background,
lighting, camera, readable text and artifacts. A reference whose state contradicts the requested
payoff, or a generated frame that carries an inherited artifact, fails before generation.

## Human performance and action feasibility

Run a timed human read of every spoken line. Record the word count, allocated time and actual read
time. Do not embed a universal words-per-minute threshold: language, performance style and speaker
matter. A line fails when the timed read exceeds its allocation, sounds unnaturally rushed, or only
narrates what the image already shows.

For every shot, record actor count, object interactions, critical beats, cuts and the required end
state. The reviewer judges those counts against the exact model and serialized runtime settings.
`human_review_required` is not a pass. Prompt prose cannot compensate for a runtime that cannot
execute the cuts or actions.

Classify creator-led work explicitly. A visible face is not automatically UGC. A synthetic creator
may be a paid advertorial presenter, but may not claim personal customer experience. A
`permissioned_customer_testimonial` requires a real customer, permission and evidence references.

## Provider-effective payload

The package always records and hashes the submitted prompt. It also records the availability and
risk state of provider-effective readback. Only when that readback was captured does it record and
hash the effective prompt and review its semantic difference across audio/dialogue, visual style,
creator, text, shot count, cut grammar, claims, CTA and negatives. It always records the final
serialized media roles and provider parameters.

One policy, stated once. Where the provider exposes an effective-payload preview, capture it and
review the semantic diff; a material rewrite blocks the package. Where the documented CLI exposes
no such preview, record `availability: unavailable`, carry `hidden_transformation_risk: unknown`
and say so in the note - and execution may still proceed on that honest unknown. Presenting an
uncaptured readback as `captured` is the thing that is forbidden, not proceeding without one.

What is **not** an unknown is a provider that states it will change the request. When the
non-creating cost preflight declares non-empty `adjustments`, the provider has told us the
approved request is not the request it would run. That fails closed before any reservation and
before any create call, and needs a new package, hash and approval. Do not treat a
post-generation prompt readback as pre-generation approval.

The submitted prompt must equal `generation_prompt.rendered_prompt` byte for byte. A material
rewrite blocks the package. An approved provider change states exactly what changed and who
approved it. Media positions are unique; `start_image` is singular; serialized parameters exactly
match the reviewed adapter. A storyboard that needs cuts cannot ship with a false multi-shot flag
or an empty multi-prompt payload.

## Exact-package approval and receipt

The hash covers the complete production package except `execution_approval`, which points back to
the hash. JSON key order and formatting do not change it; every execution-bearing value and every
array order does. A change to the prompt, storyboard, adapter, model, references, media roles,
parameters, effective payload, cost or gate changes the hash and invalidates approval.

Before requesting approval, show one compact execution summary:

- literal prompt and storyboard;
- model, duration, resolution and audio settings;
- reference bindings and serialized media roles;
- provider-effective readback availability and hidden-transformation risk, plus its prompt and
  semantic diff only when it was captured;
- verified unit cost, the one-pilot stop and known failure modes;
- the candidate package hash.

Use the helper to render that summary and hash:

```sh
python3 scripts/generation_gate.py summary --package path/to/production-package.json
python3 scripts/generation_gate.py hash --package path/to/production-package.json
```

Only a user approval of that exact summary and hash can populate `execution_approval`. A plan
approval, concept approval, instruction to make one video, earlier provider approval or approval of
a different hash does not count.

After the exact approval is recorded and the package validates, issue the receipt:

```sh
python3 scripts/generation_gate.py issue \
  --package path/to/production-package.json \
  --output path/to/generation-handoff.json
```

The executor may verify the pair without consuming it while preparing the command:

```sh
python3 scripts/generation_gate.py verify \
  --package path/to/production-package.json \
  --receipt path/to/generation-handoff.json
```

The one paid job then runs through the executor, which reserves and executes inside a single
process. There is no public command that reserves without running: a standalone `consume` let an
operator reserve by hand and then type their own create call, which is precisely the divergence
this design exists to prevent.

```sh
python3 scripts/higgsfield_executor.py execute \
  --package path/to/production-package.json \
  --receipt path/to/generation-handoff.json
```

The reservation is an atomic exclusive create named after the package hash, inside one fixed
ledger directory resolved from the OS account database. That path is not a flag, Python argument or environment variable,
because both were one-line ways around the single-use guarantee. Reservation happens before
spending; a provider error does not reopen the receipt, because a retry is a new external action.
No receipt, mismatch, validation error, later mutation or successful prior reservation means no
generation call.

The receipt is a deterministic integrity check, not a cryptographic identity signature. The named
approver remains an audit record; organisations that need identity assurance must add their own
signature layer.

## Raw commercial core before editing

Before post-production begins, review the raw output for hook, tension, mechanism, proof,
personality and payoff. A non-UGC premium product film may mark personality not applicable with a
specific creative reason; it may not leave the question unreviewed.

Post-production may add deterministic copy, captions, licensed audio, branding, CTA, crop and
pacing. It may not manufacture a missing opening event, belief change, performed mechanism, proof
or payoff. If the raw core fails, the asset remains `rework` even after a technically excellent
edit.

## Output, material and final-master review

The `intent_output_beat_ledger` compares intended and observed opening, reveal, proof, payoff,
final state, audio and CTA, with time and evidence. A beat written in the prompt is not observed
evidence.

Material fidelity is reviewed separately from generic finish. Record the expected and observed
appearance of applicable metal, wood, leather, textile or painted surfaces. A leather component
that renders as a rigid wooden part is hard product-fidelity rework even if its colour is correct.

When the requested deliverable is a complete ad, final-master readiness covers duration, audio,
hook and CTA, product truth, claims and rights, safe area, technical conformance and post copy. A
shot, B-roll fragment, preset or partial-spec output is non-placeable.

## User rejection and learning density

User rejection is authoritative for acceptance. It forces:

- overall `rework`;
- commercial `rework`;
- `non_placeable`;
- `forbidden_pending_new_approval` for retry.

No agent, model score or later technical review may relabel it pass, accepted, ready or Meta-ready.

Every paid job binds to a hypothesis, creative-grammar signature, before and after balance, actual
cost, output state and new learning. Repeating the same grammar with another product name is not a
new hypothesis. When the first pilot exposes a shared failure, the remaining batch stops. A
zero-credit validation correction and a credit-consuming retry are different events.

## Hard stops

Stop before generation when any of these applies:

- an available paired history was skipped;
- reference grammar or reference state is unresolved;
- speech or action feasibility failed or still needs review;
- creator testimony is unpermissioned or a claim is unresolved;
- prompt constraints conflict;
- the provider's cost preflight declares any adjustment to the approved request;
- the storyboard and runtime disagree;
- exact-package approval or receipt is missing or mismatched;
- the next paid job does not test new information.

Stop after the pilot when opening, mechanism, proof, material, final state, commercial core or user
review fails. Do not spend again until a new package with a new hash is approved.

## What the single-use guarantee does and does not cover

The reservation is an atomic exclusive file create. It guarantees exactly one thing: **for one OS
account, within its authoritative ledger directory, on one filesystem whose `O_EXCL` is honoured,
a given package hash can be reserved once.** The production API accepts no alternate ledger path.

It does not cover several machines each keeping
their own ledger, a network filesystem with weak exclusive-create semantics, or anyone deleting a
reservation file. Enforcing one-shot spending across hosts needs a shared transactional store, and
this script deliberately does not pretend to be one. Say so plainly rather than describing the gate
as tamper-proof.

Two things the canonical hash cannot do, which the verifier therefore checks field by field. The
digest deliberately excludes `execution_approval` to avoid a self-referential value, so the
approver's name and approval time sit outside it: a receipt naming someone who did not approve this
package would otherwise verify. And the receipt's own spending licence - the validation result it
claims, the hash it says was approved, the approval scope, and the one-pilot limits - is compared
against the package rather than trusted.

## The executor is the only path to a paid job

A receipt proves a package was approved. It does not, on its own, prove that the command someone
then typed is the command that was approved - and that gap is where the reviewed prompt and the
submitted prompt drifted apart.

`scripts/higgsfield_executor.py` closes it by deriving the argument vector from the package rather
than accepting one beside it:

```sh
python3 scripts/higgsfield_executor.py preview  --package path/to/production-package.json
python3 scripts/higgsfield_executor.py execute  --package path/to/production-package.json \
                                                --receipt path/to/generation-handoff.json
```

`preview` renders the exact logical vector and its digest, touching no network and reserving nothing. If
the vector recorded in the package differs from the one derived from it, the tool refuses: the
reviewed command is not the runnable command. `execute` verifies the receipt, re-derives the
vector, materialises any approved structured `@file` values in a private temporary directory,
requires the exact tested Higgsfield CLI surface (`1.1.23`), and sends the same
payload-bearing tokens to the provider's non-creating `generate cost` validator. The returned
credit estimate must be machine-readable and no greater than the package's approved maximum.
Only a successful preflight permits the ledger reservation and the one create call, which runs with
`shell=False` - all inside one process, so there is no window in which a different command could
be substituted.

There is deliberately no flag or Python argument for the prompt, the model, parameters, media or
the ledger. A different command requires a different approved package. Structured parameters
travel as single JSON arguments or package-bound 0600 `@file` values removed after the call, so a
value containing spaces, quotes or semicolons cannot become a second command. Media must be
immutable provider-side UUIDs; a local path is
refused, because uploading is a separate authorised action rather than a side effect of
generating.

**What the wrapper does not solve.** It constrains what leaves this machine. It cannot see what
the provider does after receiving it: the documented CLI surface exposes no dry-run and no
effective-payload preview, so a server-side prompt rewrite is not observable from here. The
contract therefore records the client request as exact and the provider-effective readback as
`unavailable` with the rewrite risk carried as `unknown`, rather than manufacturing a capture that
never happened.
