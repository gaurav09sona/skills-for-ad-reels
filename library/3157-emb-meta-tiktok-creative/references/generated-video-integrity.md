# Generated-video integrity

What to check on a video that came out of a generation model, and why each check exists. This
reference is the output side of `video-production-handoff.md`; the review that uses it is
`asset-and-policy-qa.md`, and the record it fills in is `qa-report`.

The failure this exists to prevent is narrow and specific: a file that passes every technical
check and is still unusable, because the words on screen are misspelled, the voice said something
nobody approved, the product changed between takes, or a test render reached an ad account.

## Contents

- Scope everything to the provider
- Generated text is a capability, not an assumption
- The frame sweep
- Audio is four questions
- Locale
- Product fidelity across frames and across the batch
- Material truth and intent-to-output beats
- Raw commercial core, editing and user review
- Placeability and provenance
- The five claim surfaces
- What none of this settles

## Scope everything to the provider

No statement of the form "generative video cannot render text" belongs in this skill. Text
fidelity, audio fidelity, identity channels and reference behaviour differ by provider, by model,
and by model version, and they change without notice. What generalises is the discipline: read the
capability at runtime, record where you read it, and let the package carry the answer.

So the contracts never encode a provider's limitation. They encode a burden of proof: a package
that wants generated text has to show the capability was verified for that exact model, and a
package that does not have to show where it said so. Both are checkable; neither assumes anything
about any particular generator.

## Generated text is a capability, not an assumption

The default is that hook copy, captions, the offer and the call to action are added in
post-production. That default is not a claim about any model's quality. It is where the burden
sits: post-production text is deterministic and reviewable, generated text is neither until
someone checks.

To generate readable text instead, the package records a runtime verification of that model's text
capability, with its source and retrieval time, plus a named approver and an approval time. The
adapter must also record text rendering as permitted. Any of those missing and the package cannot
be approved.

A no-text render carries the other half of the proof. The literal instruction that suppresses
readable text lives in a prompt block, and the package quotes it and names the block, so the
validator can confirm the instruction is in the thing that will run rather than in the plan around
it. On-screen lines cannot exist at all in that package, and a call to action cannot be placed on
screen. The readable words then have to exist somewhere real: overlay lines, each referenced by a
post-production task with a named owner. "Captions will be added later" is not a plan.

## The frame sweep

A prompt that forbids readable text is a request, not an outcome. Generators invent signage,
watermarks, subtitles and captions under explicit negative instruction, so the render is swept
before anyone believes it.

Sweep at **at least two frames per second**. A sparser sample walks past a caption that was only
on screen for half a second, which is long enough for a viewer and long enough to be wrong.

Optical character recognition misreads. A named defect is therefore confirmed at native resolution
before it is written down as a defect, and a finding withdrawn as a recognition artifact is
confirmed the same way. Both directions matter: naming a defect that does not exist damages the
review's credibility exactly as much as missing one. Unapproved text that survives native-resolution
confirmation withholds the pass.

## Audio is four questions

A transcript answers one question: are the approved words in there? That measure is blind to
everything that makes speech unusable. Coverage can be complete while most of what is audible was
never approved, while the delivery is unintelligible, or while the brand name comes out as
something else.

So audio is reviewed as four independent dimensions, each with its own result and its own
applicability:

- **approved-line coverage** - is every approved line present?
- **precision** - is anything said that nobody approved? No added claims, no invented lines.
- **intelligibility** - can a listener actually make out what is said?
- **brand-name pronunciation** - does the name come out as the name?

**A transcript alone cannot pass any of them.** A pass requires a human listen and the listener's
name. This is the one place where the contract insists on a person, because the failure mode is
audible and invisible in text.

Both brand states - whether the approved lines carry it, and whether the output says it - are facts
an applicable audio review has to establish, not blanks. Only one of the four dimensions can then
genuinely not apply: brand-name pronunciation. It is inapplicable when the brand is absent from the
approved lines **and** absent from the output - both states are recorded,
because off-script is exactly where a mangled brand name turns up, and the approved lines alone
cannot establish that the question does not apply. Marking it inapplicable also requires the reason
and the evidence. The other three exist for any spoken track at all and cannot be waved away, and an
inapplicable dimension carries no result - it is not a quiet pass.

The two brand states also decide two other dimensions. A brand the output says and no approved line
carries is unapproved speech, so precision fails whatever the tolerance is set to. A brand an
approved line carries and the output never says is a missing approved line, so coverage cannot pass.

Precision is judged against a **tolerance the review declared and can defend**, not against a number
this contract chose. Record the measured off-script share, the tolerance, and the tolerance's basis -
where it came from, ideally the approved package, written before the render existed. A share above
the tolerance fails precision. A tolerance with no recorded basis is a number picked after seeing the
output, which is why the basis is required rather than encouraged.

The tolerance is not a loophole. Unapproved claims fail through the claim surfaces, unintelligible
delivery fails through intelligibility, and an unbriefed language fails through the locale review -
whatever the precision tolerance is set to.

## Locale

The market and the spoken language are stated in the package and re-read off the output. A
language or an alphabet that was never briefed - in the burned-in text or in the speech - is a hard
rework. Not a note, not a minor finding: the review's verdict has to be rework or blocked.

The reason it is hard rather than graded is that the failure is invisible to whoever briefed it and
visible to every viewer in the target market.

## Product fidelity across frames and across the batch

Product identity drifts *within* a render and *between* renders, so one still settles nothing.
Sample **at least six frames** per output and compare them across five axes: finish, element count,
relative scale, mount and the required end state the package recorded. Each axis is declared
applicable or not with a reason, all five are accounted for, and what was actually checked must equal
what applies - sampling six frames and comparing nothing about them is not a fidelity review. The
end-state axis always applies to a video, because every video has a state its final frames hold.
`other` is additive: a sixth thing worth checking, never a substitute for one of the five.

Generic finish is not enough for products whose material is part of their truth. Review applicable
metal, wood, leather, textile and painted surfaces by expected and observed appearance with frame
evidence. A component that keeps its colour but changes material is a hard fidelity failure.

When several outputs share one authoritative reference set, compare them against each other too.
A fixed reference is not by itself a fidelity control: identical references can still produce
outputs that disagree about finish or component count, and that disagreement is only visible from
outside a single file. Disagreement withholds the pass.

Verifiable attributes are what make this checkable. "Premium looking" cannot be compared between two
renders; "four arms", "anodised on beech" or "solid wall only" can. Counts are the clearest kind but
not the only kind, and the contract asks for the attributes that actually apply rather than a
required number of them.

**What this does not require.** There is no minimum number of reference stills, and no requirement
to populate any particular identity channel. Both have been asserted and neither survives: a fixed
count does not predict fidelity, and a channel that has not been verified active for the exact
model is not a control. Reference sufficiency is settled by one pilot against the model that will
actually run, and a dedicated identity channel is used only where it was verified active.

## Placeability and provenance

Technical cleanliness is not clearance. A short variant, a low-resolution test, a preset, an
empty-prompt render or any output that names no approved concept is not an ad master and cannot
become one by looking fine.

`provenance` records the concept behind the asset, whether a prompt existed at all, what class of
output it is, whether it is a full-spec render, and the reviewed placeability state. Placeability
is a state someone decided, with their name and their basis on it - never inferred from the
absence of findings. An unreviewed placeability withholds the pass, and a non-placeable output
cannot receive a passing verdict at all.

This is the gate that keeps a technical experiment out of an ad account.

## Material truth and intent-to-output beats

Record intended and observed opening, reveal, proof, payoff, final state, audio and CTA separately,
with time and evidence. A beat written in the prompt did not happen unless it is visible or audible
in the output. Review the required final state after the action, not only product identity: a video
that solves a problem and then restores the problem state has failed its claim.

## Raw commercial core, editing and user review

Judge hook, tension, mechanism, proof, personality and payoff on the raw generation before editing.
Post-production may complete deterministic copy, captions, licensed audio, branding, crop, pacing
and CTA. It may not create the missing advertising idea. A raw-core failure remains rework after a
clean edit.

When a complete ad was requested, review duration, audio, hook and CTA, product truth, claims and
rights, safe area, technical conformance and post copy together. A shot or partial-spec render is
non-placeable.

The user's rejection overrides every automated, model or agent pass. Record `rework`,
`non_placeable` and `forbidden_pending_new_approval`; never relabel the asset accepted or ready and
never launch a credit-consuming retry from that review.

## The five claim surfaces

A claim reaches an audience through more than the copy field it was written in. Recheck all five:

- the **prompt** that was submitted,
- the **spoken transcript** of what was actually said,
- the **text found on screen** by the sweep,
- the **post-production copy** added in the edit,
- and the **offer as the destination states it**.

Every surface is either checked, with the method recorded, or declared inapplicable with a reason - a
silent render has no spoken transcript, and a creative with no destination has no destination-facing
offer. An inapplicable surface carries neither a check, a method nor a finding; it is genuinely out
of scope rather than quietly cleared. And "genuinely" is checked rather than trusted: each surface's
applicability is cross-read against the rest of the report - the prompt surface against whether a
prompt exists, the transcript against whether audio was reviewed, the destination offer against
whether a destination is recorded, post-production copy against whether any exists, and the frame
text against the asset being a video at all. A sweep that finds no words is still a checked surface. All five are still accounted for; inapplicability is a
justified answer, not a smaller list.
An unresolved claim on any surface is a blocking claim-traceability failure and withholds the pass.

Review counts, bestseller and number-one positions, guarantees, material and weather-resistance
statements and offer terms are the categories that recur, and the contract names them so a finding
can be classified. They are not a closed list, and `other` exists because the next unsupported
claim will not be on it. What matters is the ledger, not the wording: a claim is resolved when a
ledger entry supports it, and unresolved otherwise.

## What none of this settles

Every check here is deterministic and applies to one asset. None of them says the ad will work.
That judgment belongs to the commercial-creative scope in `asset-and-policy-qa.md` and to a person,
and a clean sweep, a clean listen and a clean fidelity comparison never add up to it.
