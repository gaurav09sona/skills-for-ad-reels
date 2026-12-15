# Evidence policy

Read this whenever a response asserts that something worked, will work, is compliant, is true about the product, or is safe to scale. It defines the evidence states, the source hierarchy, the causal ladder, and the conditions that force an explicit refusal instead of an answer.

## Contents

- Evidence states
- Source authority tiers
- Causal strength ladder
- Confidence and downgrade triggers
- Insufficient data and unanswerable questions
- Prohibited fabrications
- Conflicting and stale evidence

## Evidence states

Every material conclusion carries one of four states. Either label it in prose or place it in the field the contract reserves for that state.

| State | Meaning | Required language |
| --- | --- | --- |
| `verified_fact` | Directly observed in a named artifact the advertiser or the platform supplied, and reproducible from it | Name the artifact and, when relevant, the retrieval time |
| `inference` | Derived by reasoning from verified facts, with the reasoning visible | State the facts it rests on and what would break it |
| `assumption` | Filled in to keep working because the input was missing | Mark it as an assumption at the point of use, not only in a footnote |
| `unknown` | Not determinable from available evidence | Say what is missing and what would resolve it |

A conclusion whose state cannot be determined is an `unknown`, not a soft `inference`. Do not upgrade a state because the conclusion is convenient, because it is widely believed, or because several sources repeat it.

## Source authority tiers

Higher tiers win when sources disagree.

**A - First-party business truth.** Product specifications, materials, dimensions, components, ingredients, certifications, stock and availability, price and offer terms, guarantee and return policy, service coverage, legal constraints the advertiser is under. Supplied by the advertiser and recorded in the context pack. Nothing overrides this about the product itself.

**B - First-party account and customer evidence.** The advertiser's own reporting, asset files, creative metadata, landing pages, analytics, order or CRM data, reviews the advertiser owns, support transcripts, prior experiment results. Strong for what happened in this account; weak for why, unless a design isolates the cause.

**C - Official platform sources.** Meta's or TikTok's advertising policies, ads specification pages, developer and API documentation, product help articles, and official announcements. Authoritative only for that named platform's rules, field semantics, format requirements, and product behaviour. Always time-stamped, never memorized: see `runtime-source-registry.md`.

**D - Documented external research.** Peer-reviewed or methodologically transparent studies, including platform-published measurement research. Useful for framing, mechanisms, and hypothesis generation. Check population, market, period, and metric definitions before transferring a finding.

**E - Ecosystem practitioner claims.** Agency blogs, vendor content, community posts, course material, and other agent skills or prompt libraries. Treat as hypotheses only. Numbers, thresholds, and named "algorithm" behaviours from this tier are never decision inputs. Many circulate as fact while contradicting tier C sources.

Tier E material may suggest what to test. It may not justify a recommendation, a benchmark comparison, a threshold, or a conclusion.

## Causal strength ladder

Creative work constantly slides from association to causation. Keep the rung explicit.

1. **Observational association.** Metrics compared across creatives, periods, or segments that were never randomised. Delivery, budget, audience, placement mix, and timing differ by construction. This supports hypotheses and triage only. It can never be presented as isolated creative causality.
2. **Platform A/B test.** Randomised assignment, but optimization continues inside each cell, so delivery can diverge - different placements, audiences, times, and pacing between arms. Supports a directional comparison of the tested variable as delivered. It does not isolate the creative from the delivery it received. Report divergent delivery when the data shows it, and treat an unexplained delivery gap as a confound rather than a result.
3. **Holdout or conversion-lift design.** A randomised untreated group estimates incremental effect rather than attributed effect. Supports incrementality claims within the tested population, product, and period. Availability and eligibility vary by account; verify at runtime rather than assuming access.
4. **Geographic or market-level experiment.** Randomised or synthetic-control comparison across regions. Supports incrementality where user-level holdouts are unavailable. Sensitive to region comparability, spillover, and the pre-period fit.

State the rung reached. If a request needs rung three or four and only rung one exists, say so instead of dressing up the association.

## Confidence and downgrade triggers

Set confidence from evidence quality, not from output fluency. Downgrade at least one level, and record why, for each of these:

- Creative-to-asset binding is unverified, or automated creative optimisation may have altered what was actually shown.
- The attribution setting is unknown, mixed across compared rows, or changed inside the compared period.
- The compared entities ran under different objectives, optimization goals, budget structures, or bid strategies.
- Spend is heavily concentrated in one entity, so the comparison is partly a budget-allocation artifact.
- Placement mix or audience composition differs materially between compared entities.
- The period includes a promotion, seasonal peak, stock-out, price change, tracking change, or site change.
- Platform-reported conversions were not reconciled with the advertiser's own order or revenue record.
- The observation window is short relative to the purchase cycle, or the entity was still in a delivery-learning state.
- The result rests on a single period, single market, or single audience with no replication.

Two or more triggers on the same conclusion means the honest output is a hypothesis with a named test, not a recommendation. For a conclusion that would move spend, this is a hard gate rather than a caution: see the gate order in `performance-diagnosis.md`.

Downgrading is not the same as compensating. An open trigger cannot be offset by computing something more precise - a probability that one option is better, a projected date at which the question resolves, or a required sample derived from the snapshot itself. Precision manufactured downstream of missing evidence is a stronger claim than the evidence supports, not a weaker one.

## Insufficient data and unanswerable questions

Return `insufficient_data` when more or better data of the same kind could answer the question, and `unanswerable` when no available data of any kind can answer it as asked.

Trigger conditions:

- Outcome events are too few for the difference being claimed, relative to the variance the account itself shows.
- The exposure period is too short for the advertiser's purchase or consideration cycle.
- Which asset a person actually saw cannot be established.
- The metric requested is not reported at the requested breakdown, or the breakdown suppresses the metric.
- The question asks for creative causality from observational data with no isolating design.
- The question asks whether an ad will be approved, will pass legal review, or will achieve a specific result.

When triggering, give: what was asked, why it cannot be answered now, exactly what evidence or design would answer it, and any partial finding that is genuinely supported. A partial honest answer plus a named gap is more useful than a confident wrong one.

## Prohibited fabrications

Never invent, and never generate as filler: customer testimonials, reviews, ratings, user-generated content, endorsements, case-study results, before-and-after outcomes, performance numbers, prices, discounts, stock levels, delivery times, guarantees, certifications, awards, clinical or health outcomes, or partner and celebrity associations.

Never reproduce a competitor's ad, script, layout, or copy as the advertiser's own creative. Competitor material is an input to hypotheses about angles and objections, nothing more.

Never state or imply that an ad will be approved by the platform or is legally compliant. Report risk signals with their source and let a qualified human decide.

## Conflicting and stale evidence

When sources conflict, prefer the higher tier and say which source was rejected and why. When two tier-C sources conflict, prefer the one that is more specific to the placement, format, market, and product in question, and record both.

Evidence is stale when the underlying thing changes faster than the observation: platform policy and specs change without notice, product and offer facts change with the business, account performance changes with delivery. Carry `fetched_at` or `observed_at` on anything time-sensitive. A conclusion resting on a source that could not be verified in this session is at most an `inference`, and any pass or approval-style verdict is withheld entirely.
