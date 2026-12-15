# Mode: asset-qa

Review an asset, copy set, and destination together before anything is used. Output is `qa-report`.

The report separates three tiers that are routinely and harmfully collapsed: what was measured, what was checked against a recorded rule or evidence artifact, and what a human or model judged. Keeping them apart is what makes the report trustworthy and reviewable.

## Contents

- Scope of a review
- Tier A - deterministic facts
- Tier B - evidence and rule checks
- Generated video carries its own checks
- The commercial-creative scope
- Tier C - judgment
- Blocking rules
- Verdicts
- What this review is not

## Scope of a review

The QA subject names one ad platform. Placement and policy retrieval must come from that platform's current official route; a source from the other platform is not interchangeable evidence. Review a cross-platform asset as separate platform-scoped subjects even when the master media file is shared.

A creative is not just a file. Review the media, the copy set, the targeting context the advertiser intends, the destination, the claims made across all of them, the rights behind every element, and the market. A compliant image with a non-compliant headline, or an accurate headline pointing at a page that contradicts it, is a failed creative.

Gather first: the asset files, the copy set per placement, the intended placements and objective, the destination URL and what it currently shows, the relevant product truths and ledger entries, the rights and provenance records, and the market.

## Tier A - deterministic facts

Measured, reproducible, and independent of opinion. Produce these with `scripts/asset_probe.py` and by direct inspection, never by estimation.

- File existence, size, hash, container, and media type.
- Dimensions, aspect ratio as measured, duration, frame rate, and audio presence.
- Presence and count of the supplied copy fields per placement.
- Traceability facts: does each asset map to a concept, and does each claim string appear in the ledger.
- Destination reachability and whether the destination resolves to the intended page.

Tier A states facts only. It does not decide whether a measured value is acceptable, because acceptability depends on placement requirements that must be verified at runtime. Record the measured value, then compare it to a verified requirement in Tier B, carrying the requirement's source and retrieval time. When the requirement could not be verified, the comparison is `needs_verification`, not a pass.

`asset_probe.py` cannot see safe areas, cropping behaviour, legibility, or policy compliance, and it must never be cited as evidence for them.

## Tier B - evidence and rule checks

Each check compares the creative to a recorded artifact - a ledger entry, a product truth, a rights record, a live policy page, a live specification page, or the destination itself. Each finding cites the artifact.

**Claim traceability.** Every factual, comparative, superlative, outcome, price, availability, and social-proof statement in any field maps to an `approved` or `conditional` ledger entry, with conditional qualifiers actually present in the creative. An untraceable claim is a finding regardless of how reasonable it sounds. Implied claims count: an image or a juxtaposition can make a claim the text avoids.

**Fabricated social proof.** Testimonials, reviews, ratings, endorsements, user-generated appearance, and result narratives must correspond to documented, permissioned customer evidence. Absence of documentation is a blocking finding, not a caution.

**Product fidelity.** Compare the depicted product to the recorded truths: geometry and shape, materials and finish, colour per variant, component count and arrangement, labels and logos and their wording and placement, proportions and scale, and functional plausibility. Any mismatch on a recorded truth is blocking, whether the asset was photographed, retouched, or generated. Generated imagery deserves specific attention to invented components, altered logos and text, impossible material behaviour, and incorrect component counts.

**Rights and provenance.** Ownership or licence for every element including music and stock, licence scope covering paid social in the target markets, releases for identifiable people and private property, expiry dates, and whether the asset was generated or materially edited with generative tools. Missing or expired rights are blocking.

**Policy risk.** Retrieve the applicable policy pages at runtime for the product category and the market, per `runtime-source-registry.md`, and check the creative, the copy, the intended targeting context, and the destination against the retrieved text. Record each finding with the exact restriction, its source URL, and retrieval time. Categories that attract stricter treatment - health and body, financial products, housing, employment, credit, minors, personal attributes, and regulated goods - deserve explicit attention, and some carry targeting restrictions the advertiser must apply at setup rather than in the creative. Disclosure and labelling behaviour around generative content is platform-managed and version-dependent; verify it rather than asserting it.

**Market and regulatory layer.** The national regulator's requirements are separate from platform policy and are not enforced by the platform. Retrieve the governing rule for the market when a claim, a price presentation, a discount mechanic, or a professional credential is involved. Report the requirement and route it to the advertiser's qualified reviewer.

**Destination match.** The destination must confirm the promise: the same product and variant, the same offer and price, the same qualifiers, and the same availability. A mismatch is both a conversion defect and a policy risk. Check what the page shows now, not what it showed when the brief was written.

## Generated video carries its own checks

A video that came out of a generation model needs checks that a photographed asset does not: a frame
sweep for text nobody asked for, speech reviewed on four independent axes with someone actually
listening, the shipped language and alphabet compared to the brief, fidelity sampled across frames
and across the batch, an explicit placeability decision, and a claim recheck across all five surfaces
a claim can reach. Those are set out in `generated-video-integrity.md` and recorded in the
`ocr_sweep`, `audio_review`, `locale_review`, `fidelity_sampling`, `provenance` and `claim_surfaces`
sections of the report.

Two of them change a verdict outright rather than adding a finding. An unbriefed language or alphabet
forces rework. A non-placeable or unreviewed output cannot receive a passing verdict, whatever the
file measures clean at.

## The commercial-creative scope

Technical facts, product fidelity and claim or policy risk say whether an asset is safe and correct. None of them says whether it works as an advertisement. Those are four independent review scopes, and `review_scope` records which ones this report actually covers. An out-of-scope area is not a pass.

A generated video always brings commercial review into scope, because the failure it is prone to is precisely a file that is technically clean and commercially empty: a camera move onto the product, hands adjusting it, catalogue narration, nothing readable with the sound off, no reason to stop scrolling and nothing to do at the end.

Assess it dimension by dimension: the opening hook, narrative progression, proof, pacing, the product's role, audio and sound-off comprehension, the call to action and offer, authenticity, and match between the brief and the delivered asset. Each dimension carries its result, who judged it, the finding, and the evidence behind the finding.

`commercial_verdict` is independent of the technical verdict, and `not_assessed` is never an acceptance. The overall verdict cannot pass while the commercial review has not, and a video cannot pass overall on technical and fidelity scopes alone. Say the two verdicts separately in the report so that "the files are clean" can never be read as "the ads are good".

A commercial failure withholds acceptance and forces rework. It does not, by itself, produce a policy or evidence block: a block still needs an artifact-backed finding - a contradicted product truth, an untraceable claim, missing rights, a retrieved policy restriction. Subjective judgment can stop an asset from shipping without pretending to be a compliance finding.

Predictive scores and automated creative scorers are supplemental evidence. They may inform a dimension and they may never decide one on their own, and they are never the acceptance oracle.

## Tier C - judgment

Human or model assessment of things no measurement settles: clarity of the proposition in the first moments, legibility in realistic viewing conditions, brand fit and tone, emotional register, cultural appropriateness in the market, distinctiveness against the advertiser's own recent output, and whether the creative earns the claim it makes.

Record each judgment with its asset evidence, the accountable judge and an offset-aware review time. A passing commercial dimension requires a named person who actually inspected the asset. A model, predictive score or automated signal can recommend, rework or escalate and can supply supplemental evidence; it cannot pass a dimension or accept the ad. When model judgment is used, use a different model instance than the one that produced the creative, randomise the order when comparing options, and treat wide disagreement between judges as a signal to escalate to a person rather than to average the scores.

Tier C findings can recommend, rework, or escalate. **Tier C alone can never block an asset.** A block requires a Tier A fact or a Tier B artifact-backed finding.

## Blocking rules

Block when: a recorded product truth is contradicted; a claim is untraceable, unsubstantiated, or missing its required qualifier; social proof is fabricated or undocumented; rights or releases are missing or expired; the destination contradicts the creative; or a retrieved policy restriction is directly matched by the creative.

Say why the block exists in the terms the evidence supports. A claim blocked because the advertiser supplied no substantiation is **unsubstantiated** - blocked here, by this review. It is not platform-prohibited or unlawful unless a rule retrieved in this session, or a qualified-review artifact the advertiser supplied, says so, with its source, retrieval time, market and scope recorded on the finding. Where legal exposure is plausible and nothing was retrieved, route it to a reviewer qualified in that market and describe the exposure plainly; do not name statutes, regulators or current legal requirements from memory as the authority. See `context-and-claims.md` for the status definitions.

Withhold a pass, without necessarily blocking, when a required policy or specification source could not be verified in this session. That state is `needs_verification` and it names the source to check. Never resolve an unverifiable check by falling back to a remembered value.

## Verdicts

Give an overall verdict of `pass_with_notes`, `needs_verification`, `rework`, or `blocked`, plus per-finding severity and the specific remedy. `pass_with_notes` means no blocking finding survived and every volatile comparison was verified against a retrieved source in this session. Nothing in this mode produces an unqualified pass.

**A verdict of `needs_verification`, `rework` or `blocked` cannot support a launch recommendation of any kind.** That includes the tempting middle path: suggesting the advertiser ship a stripped, shortened or alternate version with the problem lines removed. An unresolved review has not established what the remaining creative is - the asset may be unmeasured, the specification unretrieved, the policy position unread, the rights unrecorded, the product fidelity unchecked, the destination unseen - and removing two claims resolves none of that. Recommending a variant under those conditions converts a documented non-answer into implied clearance, which is exactly the failure the verdict exists to prevent.

The only release advice available on an unresolved review is to hold until the named gates are verified. A revised asset goes back through the review; it does not inherit clearance from a review that never gave any. Naming what a compliant version would probably look like is useful guidance and should be given - but as a rework instruction, not as permission to run it.

When a creative is blocked for a claim or fabrication reason, offer the evidence-safe alternative: what could be said with the evidence that exists, or what evidence would be needed to say the intended thing. A block that ends without a path forward gets ignored or worked around.

## What this review is not

This review reports risk signals. It does not guarantee that the platform will approve the ad, that a regulator will accept it, or that it is legally compliant. Ad review is automated, partly opaque, and subject to change, and legal compliance is a determination for the advertiser's qualified adviser. Say this plainly in the report rather than implying an authority the review does not have.
