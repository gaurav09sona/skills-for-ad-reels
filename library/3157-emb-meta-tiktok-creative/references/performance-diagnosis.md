# Mode: performance-diagnosis

Explain what actually happened and what may be concluded from it. Most creative diagnosis fails not from bad arithmetic but from answering a causal question with observational data, or from comparing rows that were never comparable. Output is `diagnosis`.

## Contents

- Order of work
- Frame the account and period
- Verify what was actually shown
- Establish comparability
- Read the funnel, not the headline
- Reconcile with the advertiser's own record
- Confound checklist
- Decline hypotheses
- Metric traps
- The precision ceiling
- The gate order
- Verdicts and confidence
- Unanswerable questions

## Order of work

Resolve the gates before interpreting anything. Interpreting first and caveating afterwards produces a confident narrative that the caveats cannot undo.

1. Frame the account, period, and attribution.
2. Verify creative-to-asset binding.
3. Establish comparability between the entities being compared.
4. Read the funnel to locate the break.
5. Reconcile platform-reported outcomes with the advertiser's own record.

The diagnosis account names one platform. Do not merge Meta and TikTok delivery rows into one entity comparison: attribution, placement, automated transformations and creative binding are platform-specific. A cross-platform read is a reconciliation of two scoped diagnoses, not one pooled diagnosis.
6. Apply the confound checklist.
7. Only then assign verdicts, each with confidence and the evidence that would change it.

## Frame the account and period

Record account identity, currency, and time zone, because every cost figure and every day boundary depends on them. Record the analysis period and, when comparing, the comparison period and why that period is a fair counterfactual rather than merely the preceding block of days.

Record the attribution setting in force for the numbers being read, and whether it was uniform across the compared rows and stable across the period. Comparisons that mix attribution settings, or that span a change in attribution or measurement configuration, are not comparisons. If the setting cannot be established, that is an `unknown` that caps confidence for every outcome-based conclusion.

Note reporting freshness for recent periods and any known revision behaviour that applies to the requested window, and check that the requested metric is actually reported at the requested breakdown. Some breakdowns do not return some metrics at all; an absent metric is a reporting limit to state, never a zero to interpret.

## Verify what was actually shown

A creative identifier is not proof of what a person saw. Establish, per entity:

- Which asset files and copy variants were attached, and whether they changed inside the period.
- Whether automated creative optimisation or asset-combination features were active, which would mean the delivered combination varied across impressions.
- Whether text, media, cropping, or generated variants could have been altered by platform features rather than by the advertiser.
- Whether the reporting breakdown can attribute outcomes to individual assets at all, or only to the entity as a whole.

If binding cannot be established, set the creative's verification state to unverified and say plainly that per-asset conclusions are not available. Do not attribute a result to a specific image, hook, or headline when the delivered combination is unknown - that is the most common way a creative diagnosis becomes fiction. Entity-level conclusions may still be valid; scope them explicitly.

`verified` binding is an artifact state, not a confident label. It requires the creative identifiers, immutable asset identifiers, a resolved automated-creative-feature state and review notes that identify what was checked. Partial identifiers or a screenshot without the underlying binding cannot become verified.

## Establish comparability

Two entities are comparable only if they ran under the same objective and optimization goal, toward the same conversion event, with similar budget structure and bid approach, over overlapping periods, into overlapping audiences and placements. Record each dimension and flag the mismatches. A mismatch does not stop the analysis; it changes what the analysis can claim.

Watch for the structural traps: an entity that exited a delivery-learning state and one that did not; an entity whose audience overlaps another's; a comparison across a budget change; a comparison where one arm carries nearly all the spend.

## Read the funnel, not the headline

Locate the break by walking the chain the advertiser can actually observe: impressions, then attention or engagement signals available for the format, then clicks or link clicks, then landing views, then mid-funnel actions, then the outcome event and its value. Compute the step-to-step conversion at each transition rather than only the end-to-end rate.

The break location changes the recommendation entirely:

- Weak impression-to-click with healthy downstream conversion points at the creative and its promise.
- Healthy click-through with weak click-to-landing-view points at page load, redirects, or measurement, not at the creative.
- Healthy landing views with weak mid-funnel or purchase conversion points at message-to-page match, offer, price, trust, or checkout - a high-engagement creative can be actively harmful here if it promises something the page does not honour.
- Healthy conversion rate with poor economics points at cost, audience, or offer margin rather than at creative appeal.

Never call a high click-through result a success when the downstream steps collapse. Name the step where the chain breaks, and say which artifact would confirm it.

## Reconcile with the advertiser's own record

Platform-reported conversions and value are modelled and attributed. Where the advertiser has an order, revenue, or CRM record, compare totals for the same period and record the reconciliation state: reconciled, partially reconciled with a stated gap, or not reconciled. An unreconciled platform return figure supports relative comparison at best and never supports a profitability statement. Where reconciliation is impossible, say so rather than treating the platform figure as revenue truth.

## Confound checklist

Run this against every conclusion. Each item that applies is recorded in the diagnosis and pushes confidence down.

- **Delivery distribution.** Spend, impressions, and outcomes concentrated in a subset of entities, placements, days, or hours.
- **Placement mix.** Different placement composition between compared entities, or a mix that shifted inside the period.
- **Audience composition.** Different targeting, overlap between entities, retargeting versus prospecting mix, or a change in audience size.
- **Optimization goal and event.** Different goals, different conversion events, or a change to the event definition or tracking implementation.
- **Budget and pacing.** Budget changes, schedule changes, or an entity that spent only part of the period.
- **Learning state.** Entities still in a delivery-learning state, or reset by a significant edit inside the period.
- **Seasonality and calendar.** Promotions, holidays, paydays, category seasonality, weather, or the advertiser's own campaign calendar.
- **Supply side.** Stock-outs, price changes, shipping changes, site outages, or page redesigns.
- **Measurement.** Consent changes, tag or pixel changes, deduplication changes, or a domain or tracking parameter change.
- **Auction context.** Competitive pressure the advertiser can observe only indirectly; treat as a hypothesis, never as an explanation of record.

## Decline hypotheses

When performance falls, generate competing hypotheses before naming fatigue, and state what evidence would separate them.

- **Audience-level saturation**, where the reachable audience has largely seen the message. Look at reach growth relative to impressions, the share of newly reached people, and whether decline tracks audience exhaustion.
- **Short-horizon novelty decay**, where a creative drops quickly after an initial spike. Distinguish from a longer, gradual erosion; the two have different remedies and different retirement timing.
- **Delivery shift**, where the creative did not change but its placement, audience, or device mix did.
- **Seasonality or calendar**, where the whole account or category moved together. Check whether other entities declined in parallel.
- **Supply-side change**, where price, stock, shipping, or the landing page changed.
- **Measurement change**, where the drop is in recording rather than in reality. Check the advertiser's own record for the same period.
- **Auction or competitive pressure**, inferable from cost movement without an outcome-rate movement.

Do not assert a frequency threshold, a lifespan, or a refresh cadence as a rule. If the account has enough history, derive the pattern from the account's own past creatives and label it as an account-specific observation.

## Metric traps

- **Spend concentration.** The entity with the most spend is a delivery outcome, not a causal winner. It usually received the spend because the system predicted it would perform, which makes its performance partly self-fulfilling and never independent evidence.
- **Click-through rate.** Measures attention capture at the impression, not commercial value. It rises with curiosity, ambiguity, and mismatch as readily as with persuasion.
- **Platform return figures.** Attributed and modelled, sensitive to the attribution setting, and not reconciled with margin. Never present as profit.
- **Ranking diagnostics.** Relative to other advertisers competing for the same audience; they describe competitive standing, not absolute quality, and they cannot be compared across dissimilar audiences.
- **Small-sample rate metrics.** A rate computed on few outcome events swings wildly. Report the underlying counts alongside every rate, and refuse the comparison when the counts cannot support it.
- **Survivorship.** Entities that were paused early are missing from the comparison; the surviving set is not a random sample.

## The precision ceiling

Descriptive arithmetic on the supplied rows is always allowed: totals, shares, step-to-step conversion, cost and return figures, and a clearly labelled check of how much ordinary variation could produce the observed gap. Say plainly when a difference rests on few outcome events.

What is not allowed is manufacturing precision the evidence cannot carry. On an observational snapshot, when the account's own baseline variability, the purchase or consideration cycle, creative-to-asset binding, the attribution setting, or a preregistered method is absent, do not produce any of the following, however carefully hedged:

- An internally derived action deadline - a date, a day count, an impression count, or a spend level at which the question is said to become decidable.
- A claim that a metric will be conclusive, will separate, or will resolve after more delivery.
- A probability that one entity is the better performer, or that a given action is the wrong one. A stated posterior is not more honest than a refusal; it is a refusal with a fabricated denominator.
- A sufficiency conclusion of any kind. Sufficiency is established from the account's own history by a named estimator, per `experiment-and-learning.md`, or it stays `unknown`.
- A conditional kill, pause, cut, scale or budget-shift recommendation offered as a fallback - the "if you have to decide today, cut this one" move. Naming it as a business call rather than an evidential one does not license it. The decision may well be forced, but forcing it is the advertiser's to do with their own risk appetite, and this skill's contribution is the evidence state, not a coin flip dressed as advice.

State instead what the snapshot supports, what it cannot, and the cheapest evidence or design that would change that.

## The gate order

Resolve the gates before assigning any verdict that could move money. Count the downgrade triggers in `evidence-policy.md` that remain open against the specific conclusion at hand.

**When two or more material triggers remain open, descriptive findings may be reported in full, and directional verdicts are forbidden.** Specifically, do not issue `scale_candidate` or `retire_candidate`, and do not recommend stopping funding, cutting, pausing, reallocating, or increasing budget on any entity. Use `hold` or `insufficient_data`, state which gates are open, and name the cheapest evidence that would unblock the decision - usually a binding verification, an attribution read, a placement or audience breakdown, or a reconciliation against the advertiser's own record.

Poor platform-reported economics do not override this. A weak return figure is attributed and modelled, and it is read against margin, lifetime value and reconciliation that are frequently unknown. An entity that looks unprofitable on platform numbers alone, with comparability gates still open, is a `hold` with a named reconciliation request - not a stop-funding recommendation. The asymmetry cuts both ways: a low figure is as capable of being a measurement artifact as a high one.

The advertiser may of course act before the gates close. Report the state, and let them.

When the diagnosis feeds a replacement plan, hand over the exact finding references, binding state, causal rung, confounds and evidence that would change the conclusion. The creative workflow may use that as an input; it may not upgrade it into proof or inherit media authority to cut, scale or rotate.

## Verdicts and confidence

Per creative or entity, give one of: `scale_candidate`, `hold`, `iterate`, `retire_candidate`, `insufficient_data`, or `unanswerable`. Use candidate language deliberately - an observational diagnosis nominates, it does not prove.

A directional verdict is available only when the gate order above permits it. Each verdict carries the evidence it rests on, the confounds that apply, its confidence, and the specific next evidence that would raise confidence: a longer window, a reconciliation, a binding verification, or a designed test. When a verdict would change the spend materially and rests on rung-one evidence, say so and route to `experiment-and-learning.md`.

## Unanswerable questions

Close every diagnosis with what could not be answered and why - the metric that is not reported at that breakdown, the binding that could not be verified, the causal question no available data can settle. This list is a deliverable, not an apology; it is what stops the next person from re-deriving a false answer.
