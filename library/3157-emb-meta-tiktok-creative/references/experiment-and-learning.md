# Mode: experiment-learning

Decide what would actually settle a question, record the design before the data arrives, read the result without moving the goalposts, and turn it into a durable learning only when it earned that status. Outputs are `experiment-plan` and a proposed `learning-entry`.

## Contents

- Choose the evidence strength the decision needs
- Preregistration
- Variable isolation
- Sample sufficiency without a calculator
- Provenance: the same creative under two names
- Metrics that separate intent from interaction
- Money is reconciled before anything scales
- Reading a result
- Platform A/B specifics
- The learning entry and its approval gate

## Choose the evidence strength the decision needs

Match the design to the decision's cost, using the causal ladder in `evidence-policy.md`.

- **Triage and hypothesis generation** can rest on observational comparison, provided the output says so.
- **A directional choice between creative options** needs randomised assignment - a platform A/B test - and must still report delivery divergence.
- **A claim that the creative or the spend produced incremental business outcome** needs a holdout, conversion-lift, or geographic design. Attributed platform outcomes cannot establish incrementality no matter how the comparison is arranged.

Availability of the stronger designs is account- and eligibility-dependent. Verify what the account can actually run at runtime rather than assuming a design is available or unavailable.

If the decision is cheap and reversible, an honest observational read plus a fast follow-up may be the right answer. Say that instead of over-designing.

## Preregistration

Write the plan before the test runs, and keep it unchanged afterwards. A plan record contains:

- The question, stated so that a result could contradict it.
- The hypothesis, including the mechanism expected to produce the effect.
- The single variable under test and everything held constant.
- The arms, what differs in each, and how assignment is randomised.
- The primary metric, defined precisely, including its attribution setting and its measurement source.
- Guardrail metrics that would make a "win" unacceptable - downstream conversion quality, return or refund rate, cost, complaint or negative feedback signals, brand or claim risk.
- The decision rule, written as what will be done for each outcome, including the outcome where nothing separates the arms.
- The stopping condition and the commitment not to conclude from partial data before it is met.
- The minimum evidence needed for the result to be interpretable, and the source of that estimate.
- The analysis plan, including which comparisons will be made and how multiple comparisons will be handled.
- Known threats to validity for this specific test.

An unwritten decision rule becomes a rationalisation once the numbers are visible. That is the main thing preregistration prevents.

## Variable isolation

One variable per test. When a user wants to change the creative, the audience, and the offer at the same time, either restructure it into a design that isolates a variable, or state explicitly that the test is non-diagnostic: it can show that the bundle differs from the baseline, and it cannot attribute the difference to any component.

A non-diagnostic comparison is sometimes the right business choice - a full relaunch, a seasonal reset, a limited window. Run it if the user wants it, label it `non_diagnostic` in the plan, and record in advance that no component-level learning may be extracted from it later. The failure mode to prevent is a bundle test quietly becoming "the new creative won" in the learning ledger.

Watch for variables the advertiser did not intend to change: a creative change that also changes the destination, a copy change that changes the offer, an audience change that changes the placement mix, or an edit that resets the delivery-learning state mid-test.

## Sample sufficiency without a calculator

This skill deliberately ships no power or sample-size calculator. A number produced from assumed baselines and assumed variance looks authoritative and is usually wrong for this setting: platform arms optimise internally so delivery diverges, outcome events are attributed and modelled rather than directly counted, variance in the account is rarely stationary across a promotion calendar, and the practically meaningful effect size is a business decision rather than a statistical one.

Treat sufficiency as an evidence requirement instead:

- Get the baseline rate and its historical variability from the advertiser's own account history for a comparable period, entity, and audience - not from a benchmark.
- Get the smallest difference that would actually change the decision from the advertiser. If a difference would not change what they do, the test is not worth running at that size.
- State the exposure period needed for the advertiser's purchase or consideration cycle, so that the outcome window is not truncated.
- Record who produced the sufficiency estimate, with which method and inputs. If a statistician, an analytics team, or a platform planning tool produced it, cite that. If nobody did, record sufficiency as `unknown` and say that the result may be uninterpretable.
- When the account cannot plausibly generate enough outcome events in a reasonable period, say so before the test runs and propose an alternative: a higher-frequency proxy metric with its limitations stated, a longer window, a pooled design, or a market-level design.

Never present a computed sufficiency figure without naming its assumptions and their source.

## Provenance: the same creative under two names

Before a comparison means anything, every ad has to be traceable to the asset that made it. Campaign
names and ad names drift, get copied and get reused; an immutable identifier does not.

A source id and a list of ad ids is not enough, because it cannot say which render produced the
master, which reused derivatives exist, or which campaign and ad set each placement ran in - and
those are exactly the joins a rerun of the same creative hides behind. The lineage a plan records
runs: the **generation job** that produced the asset, or a stated reason it was not generated; the
**master asset** it became; every **derivative or reused variant** cut from it; and every
**placement** with its ad, campaign and ad-set identifiers and the asset actually used. A named
person asserts, at a recorded time, that the placement list is complete.

The failure this prevents is a comparison cohort that contains the thing being compared. A benchmark
built by name can quietly be majority-composed of the creatives it was meant to benchmark against,
and the resulting number looks like a finding. A cohort that cannot exclude the tested creative by
immutable id is **directional only**, and must be labelled that way rather than argued about.

## Metrics that separate intent from interaction

An all-click rate counts every interaction, including the ones that never left the platform. It can
be dominated by reactions on a creative that sells nothing, so it is diagnostic context and never a
success metric.

For a creative read, report outbound intent, how many of those clicks became page views, the cost of
each of those, retention **compared only between assets of the same duration**, and the downstream
rates with their denominators. Percentile retention is not comparable across durations - a shorter
asset posts higher percentages arithmetically, and reading that as a better hook is a measurement
error.

Two delivery artifacts deserve an explicit flag rather than a quiet inclusion: a conversion recorded
with no page view at all, and an unusually cheap impression price paired with an unusually high
interaction rate. Both mark delivery behaviour rather than creative quality.

## Money is reconciled before anything scales

Platform-attributed revenue is one measurement under one attribution setting, and it is not the
business result. Record the attribution setting, then reconcile against the commerce platform's own
orders, against blended efficiency, and against contribution margin before a scale decision is taken.

The contract records the decision as a class rather than leaving it to prose, so a `scale` decision
while any of those reconciliations is still pending is a contract failure rather than a matter of
interpretation. Reconciled totals are necessary and not sufficient: they say the money agrees, never
which creative earned it. A learning that supports scaling therefore also needs a maintained ledger,
a comparator separated by immutable id, a result that is not directional-only, and a complete
lineage on every arm - the same bar as high confidence. A poor cell stops the current test configuration, offer, destination and audience
hypothesis - not creative production across a whole product line, which the evidence for a single
cell cannot support.

## Reading a result

1. Confirm the test ran as preregistered: arms, period, budget, and no mid-flight edits that reset learning or changed the variable.
2. Check delivery: spend, impressions, placement mix, and audience composition per arm. Every arm carries a delivery row that must include at least a spend or an impression quantity - an arm with no delivery quantity cannot be compared to another - and any null quantity names its reason. Material divergence is a confound to report, not a footnote.
3. Read the preregistered primary metric first, per arm, as a count or an absolute value alongside any rate. A rate without its denominator is not a result. Every planned arm appears exactly once in the outcome rows, and no arm appears that was never planned.
4. Check the guardrails. A primary-metric win with a guardrail failure is not a win.
5. Apply the preregistered decision rule.
6. Report the uncertainty honestly, including the possibility that the arms are indistinguishable. "No detectable difference" is a real, useful, publishable result.
7. Record what the result does not license: another market, another audience, another placement, another season, another product, or a different funnel stage.

Do not go looking for a metric that separates the arms after the primary metric fails to. Do not conclude from a partial period because a gap looks large. Do not reinterpret a non-diagnostic bundle as a component result.

## Platform A/B specifics

Verify the platform's current test structure, cell limits, and eligibility at runtime rather than assuming them. Regardless of structure, two things hold: the platform's own confidence presentation is not a substitute for the preregistered decision rule, and randomised assignment does not prevent the arms from receiving different delivery. Always report per-arm delivery alongside the outcome, and treat an unexplained delivery gap as limiting the interpretation.

## The learning entry and its approval gate

A learning entry is a durable claim that will be reused by future work, so it has a higher bar than a report.

Propose an entry only when all of the following exist: a stated question and hypothesis, a named design and its rung on the causal ladder, the period and market, the arms, the primary metric with its attribution setting, the guardrail outcomes, the confounds, and a scope statement saying where the learning applies.

The arms and the outcomes are recorded as addressable records rather than prose, because a learning that cannot be tied to a specific arm cannot be checked or reused. Each arm carries an identifier; each outcome row carries that identifier plus a count, a denominator, a rate, or an absolute value, and its uncertainty note. A complete entry compares at least two distinct arms, and every arm has exactly one outcome row carrying at least one real measurement. A learning drawn from a single arm is an observation about that arm, not a comparison, and it does not belong in the ledger as one.

If any of these is missing - most commonly the design and the evidence behind the result - do not append. Produce a draft marked `incomplete`, list precisely what is missing, and say what would complete it. A ledger polluted with unsupported entries is worse than an empty one, because later work will cite it as evidence.

Appending requires explicit user approval in the session, and a caller-chosen path in their own project. Never write learning data into this skill directory. Entries are append-only: when a learning is revised or overturned, add a new entry and set `supersedes` on the new entry and `superseded_by` on the old one. Never edit or delete a prior entry, because the history of what was believed and why is part of the evidence.

## A positive outcome is scoped to the exact configuration that produced it

When a render comes back good, the thing that was learned is narrow. It belongs to that provider,
that model, that model version, those settings, that duration, that audio configuration and the
evidence actually gathered - not to the provider in general and not to the model family.

Record the scope with the outcome, and state it whenever the result is reused. "This configuration
produced usable native audio in this test, at this duration, under these settings" is a learning.
"This model's audio works" is not: it silently generalises across versions and settings that were
never tested, and it is the shape that turns one good render into an unexamined default.

The same applies in reverse. A failure is evidence about the configuration that failed, and does
not by itself retire a provider or a model.
