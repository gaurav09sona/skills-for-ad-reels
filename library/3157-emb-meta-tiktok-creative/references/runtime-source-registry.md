# Runtime source registry

This is a routing and verification protocol, not a copy of Meta's or TikTok's rules. It stores where authoritative information lives, how to retrieve it, how to record the retrieval, and what to do when retrieval fails. It deliberately stores no platform values, because those values change without notice and a stored copy silently becomes wrong.

## Contents

- Never hardcode these
- Authority tiers for platform facts
- Source families and retrieval rules
- Verification metadata
- Staleness and failure behaviour
- Retrieval etiquette and limits
- Provider capability is a runtime fact, not a property of "AI video"

## Never hardcode these

Do not carry any of the following in instructions, references, briefs, or answers as a remembered value. Resolve each one at the moment it affects a decision.

- Placement and format requirements: aspect ratios, pixel dimensions, file size and duration limits, supported codecs, text and headline length limits, safe-area proportions, carousel and collection card counts.
- Policy text and category rules: prohibited and restricted content wording, special ad category definitions and targeting restrictions, disclosure and labelling requirements, market-specific advertising law.
- Product and API surface: available objectives, optimization goals, placements, creative features and enhancement flags, field names and enum values, API version, deprecation dates.
- Generative provider surface: model names and roles, parameter names and accepted values, batch and duration limits, resolution and audio options, prompt-enhancement behaviour, prompt-structure guidance, and unit costs.
- Delivery and system behaviour: learning-state thresholds, edit types that reset learning, auction and ranking behaviour, reporting refresh cadence, attribution defaults, data-retention windows, breakdown compatibility.
- Any benchmark: click-through, conversion, cost, return, frequency, or engagement rates presented as normal, good, or a cutoff.

If a user asks for one of these, retrieve it. If retrieval is impossible in the session, say so and give the exact source to check, rather than supplying a remembered number.

## Authority tiers for platform facts

1. **The selected platform's official documentation and policy pages** for rules, specifications, field semantics, and product behaviour. A Meta source is not TikTok evidence, and vice versa.
2. **The selected platform's official ads tooling connected to the account** for account-specific truth: entity configuration, reported metrics, field catalogues, help content, and eligibility. Read operations only.
3. **The advertiser's own artifacts** for what actually shipped: asset files, exports, screenshots, landing pages.
4. **Everything else** as hypothesis only, never as a platform fact.

## Source families and retrieval rules

**Meta advertising policy and standards.** Use Meta's Transparency Center advertising standards index at `https://transparency.meta.com/policies/ad-standards/` and the specific category page that applies to the product. Retrieve the category page, not only the index, because the checkable creative restrictions live in the category page. Quote the exact restriction and record the URL and retrieval time.

**TikTok advertising policy and standards.** Use TikTok's official advertising-policy index at `https://ads.tiktok.com/help/article/tiktok-advertising-policies` and the applicable category or creative-and-landing-page article beneath it. The general index is routing, not evidence for a specific verdict. Do not transfer a Meta restriction, category or disclosure rule to TikTok.

**Format and placement specifications.** For Meta, the ads guide at `https://www.facebook.com/business/ads-guide/` exposes format, placement and objective combinations. For TikTok, start from the official Business Help Center and retrieve the exact current format-and-placement article, such as the in-feed specification route at `https://ads.tiktok.com/help/article/tiktok-auction-in-feed-ads`. A value from a neighbouring format, placement, objective or platform is not a substitute.

**Developer and API reference.** Use `https://developers.facebook.com/docs/marketing-api/` and `https://developers.facebook.com/docs/graph-api/changelog` for Meta creative structures and versioned field semantics. Use TikTok's official Business API documentation at `https://business-api.tiktok.com/portal/docs` for TikTok field names and semantics. Retrieve the exact selected-platform page before interpreting exported data.

**Business help and creative discovery.** Meta help articles live under `https://www.facebook.com/business/help/`. TikTok help articles live under `https://ads.tiktok.com/help/`; its Creative Center routing page is `https://ads.tiktok.com/help/article/creative-center`. Help pages that fail to render, return only a title or expose a different localized value are failed retrievals, not empty answers. Fall back to the selected platform's official connected tooling or ask the user to supply the relevant passage.

**Account facts.** Objective, optimization goal, budget and bid configuration, placement settings, creative composition, automated creative feature flags, delivery state, attribution setting, currency, and time zone all come from the connected official tooling or the user's export. None of them may be assumed from the campaign name.

**Market and legal context beyond the platform.** National advertising regulators and consumer-protection authorities impose requirements that the platform does not enforce, and they differ per market. Identify the governing authority for the target market, retrieve the current rule, and record it. Never assert legal compliance; report the requirement and who must sign off.

**Generative video and image providers.** Model names and identifiers, their roles and capabilities, parameter names and accepted values, batch and duration limits, resolution options, audio support, prompt-enhancement behaviour, and unit prices are all volatile provider facts. Read them from the provider's live model list, parameter schema or CLI at the moment a package is written, and stamp each with its source and retrieval time. Never carry them from memory, from a previous package, or from a third-party summary.

The callable wrapper is a separate runtime dependency. Record its identifier, reviewed provider,
tested client surface and whether it is available on the machine that would execute. A schema that
can describe a provider request does not establish that a safe wrapper exists. Provider
documentation may use a conceptual control label while the client serializes a different flag;
record the mapping and verify the resulting request rather than inferring one name from the other.

Prompt structure guidance is also a live source rather than a remembered convention. Providers publish and revise their own guidance on how prompts should be organised - labelled sections, per-shot description, how explicit cuts are expressed, how audio and physics are specified, and how long a prompt should be. Retrieve the current guidance for the model actually in use before writing the prompt; for the Seedance family this is published at `https://higgsfield.ai/blog/seedance-2-5-prompting-guide`. Record what it said and when it was read. Do not freeze any length rule, token budget or capability number into instructions: guidance that once recommended a short generic paragraph has since been superseded by labelled, scene-length structure, which is exactly the kind of drift a stored copy hides.

Account balance, credit cost and spend history are read-only runtime facts too. A previously approved maximum is not evidence of the current price.

**Research and measurement literature.** Use for mechanisms and design choices, with population, market, period, and metric definitions checked. Platform-published performance statistics are dated evidence about the period they were measured in, not a current rule; always carry their publication date.

**AI-content transparency and provenance.** Route market obligations to the current official
government or regulator source, platform disclosure and labelling behavior to the platform's
current first-party policy, and machine-readable provenance capabilities to the current C2PA
specification. Record whether generative tools were used and what provenance evidence exists, but
do not treat metadata as proof that content is true, licensed or legally compliant. A requirement
retrieved for one category, market or platform is not a universal advertiser rule.

## Verification metadata

Anything volatile that reaches an output carries, at minimum:

- `source_url` - the exact page consulted, not a section landing page when a specific page exists
- `fetched_at` - when it was retrieved in this session
- `verification_method` - how it was obtained: document fetch, connected official tooling, user-supplied artifact, or user-pasted passage
- `applies_to` - the placement, format, objective, market, or entity the value is scoped to

A value without this metadata may not be used to justify a pass, a block, or a specification.

## Staleness and failure behaviour

- **Retrieved this session.** Usable as a `verified_fact` for this session, scoped to `applies_to`.
- **Supplied by the user from their own retrieval.** Usable when they state where and when it came from; record it as user-supplied.
- **Not retrievable.** Do not substitute a remembered value. Mark the dependent conclusion `unknown`, name the blocking source, and continue with everything that does not depend on it.
- **Retrieval returned something suspicious** - a redirect, a title-only page, a localized page whose values differ, an archived copy: treat as not retrieved.
- **Any verdict that depends on an unverified volatile fact** cannot be a pass. Policy and specification checks resolve to `needs_verification` and name the source that must be checked.

## Retrieval etiquette and limits

Retrieve narrowly: the specific page for the specific decision. Do not bulk-collect policy manuals, specification tables, or competitor libraries into local storage; this skill is not a mirror of either platform's documentation and must not become one. Public creative or ad-transparency search is for a small number of targeted observations that generate hypotheses, subject to the selected platform's restrictions on collection and reuse. Reporting interfaces have request limits and their own freshness behaviour; when a limit or a data-freshness condition affects a number, surface it with the number instead of presenting the figure as settled.

## Provider capability is a runtime fact, not a property of "AI video"

Whether a given model renders readable text, holds a product identity across a batch, honours a
dedicated identity channel, speaks a language intelligibly or pronounces a brand name correctly is a
property of that provider, that model and that version. It changes without notice and it differs
between models from the same vendor.

Never write a capability conclusion into this skill, and never carry one from a previous package.
Read it at runtime from the provider's own current documentation, record the source URL and the
retrieval time on the verification block, and let the contract carry the answer. One provider's
weakness is not evidence about another provider, and last quarter's behaviour is not evidence about
this quarter's model.

Where a capability could not be read, that is `needs_verification` with a note naming what to check -
not a remembered default, and not an assumption in either direction.
