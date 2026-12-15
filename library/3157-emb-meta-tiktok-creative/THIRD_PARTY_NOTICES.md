# Third-party notices

Every instruction, schema, script and test in this skill is original work written for this project. **No third-party source code, instruction text or documentation prose was copied, vendored or closely paraphrased into it.** Nothing here is redistributed. The sources below materially influenced design decisions; each entry records the exact source, its licence status, the pattern that was adopted, and what was deliberately rejected.

Repository entries retain their individually recorded pin. Sources added during the creative-system
review were inspected on 2026-09-01 unless an entry states otherwise.

## Skill format and authoring standards

**Agent Skills specification** - https://agentskills.io/specification, repository https://github.com/agentskills/agentskills pinned at `69ef37e9424c0a7ea9dd2293b559e43ec8176379`, Apache-2.0.
Adopted: the portable frontmatter field set, the `scripts/` `references/` `assets/` directory convention, and the progressive-disclosure model that keeps the entrypoint short and loads mode detail on demand. Excluded: the experimental `allowed-tools` field, which this version does not use.

**Anthropic skill-creator** - https://github.com/anthropics/skills pinned at `3b3fad96af16a10759d930941b4520ba0c40edae`, path `skills/skill-creator`, Apache-2.0 per the licence file inside that skill directory.
Adopted: eval-driven iteration, and the idea of an evals file pairing a realistic prompt with an expected outcome and separately checkable expectations. This skill's `evals/evals.json` was written from scratch for this domain. Excluded: the repository has no root licence file, so licensing is per skill directory; the bundled document skills there are source-available rather than open source and nothing from them was used.

**OpenAI Codex skills documentation** - https://learn.chatgpt.com/docs/build-skills.
Adopted: the `agents/openai.yaml` interface fields and the decision to leave implicit invocation at its default. Excluded: `dependencies` and `policy` blocks, which this skill does not need.

**Local skill-creator** - `~/.codex/skills/.system/skill-creator`, bundled with Codex.
Adopted: its validation entrypoint and its guidance on scoping instructions to what changes an agent's decisions.

**Structural precedent** - `~/CodexSkills/evidence-led-ui-ux`, the user's own skill.
Adopted: the shape of an evidence policy, a routing source registry, and a repository contract test. Its domain content was not reused.

## Meta official sources

These are runtime authorities. Their locations and retrieval rules are recorded in `references/runtime-source-registry.md`; no values, policy text or specification tables from them are stored in this skill.

- Advertising Standards - https://transparency.meta.com/policies/ad-standards/ and its category pages.
- Marketing API documentation - https://developers.facebook.com/docs/marketing-api/ for creative structures, insights breakdown compatibility, reporting limits and experiment endpoints.
- Graph API changelog - https://developers.facebook.com/docs/graph-api/changelog for version support windows.
- Ads guide - https://www.facebook.com/business/ads-guide/ for per-format, per-placement, per-objective requirements.
- Business help centre - https://www.facebook.com/business/help/ for delivery and diagnostics guidance. Noted limitation: these pages frequently do not render for plain document fetchers, which the source registry treats as a failed retrieval rather than an empty result.
- Ads MCP server documentation - https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-overview. Informed the "official connected tooling" authority tier. This skill declares no MCP dependency, calls no such tool, and performs no write operation.
- Meta Business SDK - https://github.com/facebook/facebook-python-business-sdk pinned at `77aa28568809e8b6394b85006c45d13229a2637a`. **Not open source**: its licence grants use only in connection with Meta's own services and APIs. Consulted during design as a reference for creative object and field naming. No code was copied, adapted or vendored, and the skill does not depend on it.

## TikTok official sources

These are runtime routing authorities for TikTok creative work. No policy wording,
specification value, performance threshold or platform prompt is stored as a current rule.

- Advertising Policies - https://ads.tiktok.com/help/article/tiktok-advertising-policies and its current category pages.
- Ad Creatives and Landing Page policy routing - https://ads.tiktok.com/help/article/tiktok-advertising-policies-ad-creatives-landing-page.
- Business Help Center and exact format articles - https://ads.tiktok.com/help/ and, when applicable, https://ads.tiktok.com/help/article/tiktok-auction-in-feed-ads.
- Creative Center routing - https://ads.tiktok.com/help/article/creative-center. Public examples and observed patterns are hypothesis inputs, not proof of causality or reuse rights.
- Business API documentation - https://business-api.tiktok.com/portal/docs for current field names and semantics when TikTok evidence is in scope.

## Generative-provider official sources

**Higgsfield Seedance 2.5 prompting guide** - https://higgsfield.ai/blog/seedance-2-5-prompting-guide.
Adopted: the decision to retrieve current model-specific prompt guidance at runtime and to support labelled, shot-by-shot prompt sections with explicit camera, physics, lighting and audio direction when the selected provider recommends them. Excluded: frozen token ceilings, capability tables, model parameters, prices and copied documentation prose. Those remain runtime facts, and no Higgsfield code or content is redistributed here.

**Higgsfield CLI** - https://github.com/higgsfield-ai/cli, release `1.1.23` under
https://github.com/higgsfield-ai/cli/releases, MIT. The official `generate create`
and `generate cost` help established that cost accepts the same model parameters and media flags
without creating a job. Open reports https://github.com/higgsfield-ai/cli/issues/4 and
https://github.com/higgsfield-ai/cli/issues/20 documented earlier structured-object and
structured-array serialization failures. Adopted: an exact tested CLI pin, recursive typed values,
private `@file` materialisation, and a non-creating same-payload cost preflight before reservation.
Excluded: assuming that the preflight exposes the provider-effective prompt or that a historical
bug report proves the current release works or fails. No CLI code or documentation text was copied.

## Creative-capability catalogue and provenance standards

**TikTok Agentic Hub** - https://ads.tiktok.com/apps_and_agents/agentic-hub, first-party public
catalogue; no software licence or reuse grant was relied on. All listed capability cards were
inspected for reconciliation. Adopted only after abstraction: rights-aware reference analysis,
multi-format ideation and planning, localization, accessibility, creative QA and production-handoff
patterns. Excluded: stored TikTok policy or specification values, thresholds, media-buying entity
models, launch operations, provider claims, copied platform phrasing and any replication or cloning
behavior. Current TikTok policy and specification questions route to the official sources above.
No catalogue prose, prompt or code was copied.

**C2PA technical specification and explainer** -
https://spec.c2pa.org/specifications/specifications/2.4/explainer/Explainer.html. Adopted: recording
machine-readable provenance as one evidence path. Excluded: treating provenance metadata as proof
of truth, rights ownership, policy clearance or legal compliance. No specification text or code was
copied.

**Official AI-transparency guidance routing source** -
https://digital-strategy.ec.europa.eu/en/policies/guidelines-transparency-ai-generated-content.
Adopted only as the official page to retrieve when a market-specific transparency question applies.
Excluded: storing legal requirements in the skill or claiming that the skill can determine legal
compliance.

## Measurement and experiment sources

- **GeoLift** - https://github.com/facebookincubator/GeoLift pinned at `db34ea4299ff0e28515ebac502b78c076c93c905`, MIT. Adopted: market-level experimentation as a distinct rung on the causal ladder when user-level holdout is unavailable. No code used; the R dependency was deliberately not introduced.
- **Robyn** - https://github.com/facebookexperimental/Robyn pinned at `5915aa9d5d31d8947a274aa00fdf30b8947823e5`, MIT, last commit in 2025. Reviewed and not adopted: marketing-mix modelling is out of scope for creative-level decisions, and the slower maintenance cadence is itself a reason to keep it outside the skill.
- **Kitada, Iyatomi and Seki, "Ad Creative Discontinuation Prediction with Multi-Modal Multi-Task Neural Survival Networks"**, Applied Sciences, 2022 - https://arxiv.org/abs/2204.11588. Adopted: the conceptual separation between short-horizon and long-horizon creative decline, expressed in this skill as competing hypotheses to discriminate rather than as a threshold or a lifespan. No model, dataset or reported figure was adopted.
- **Shi and colleagues, "Judging the Judges: A Systematic Study of Position Bias in LLM-as-a-Judge"** - https://arxiv.org/abs/2406.07791. Adopted: randomised presentation order and repeated-judgment stability when model judgment is used in Tier C.
- **"Self-Preference Bias in LLM-as-a-Judge"** - https://arxiv.org/html/2410.21819v2. Adopted: the requirement that the model judging a creative is not the instance that produced it.
- **Bhat, Browne and Bingemann, "Creativity Benchmark"** - https://arxiv.org/abs/2509.09702, research preprint. Adopted: automated creative judgment remains supplemental and cannot replace accountable human acceptance. Excluded: carrying study rankings, samples or reported scores into runtime rules.
- **Hou, Kovashka and Li, "Leveraging Large Models to Evaluate Novel Content"** - https://arxiv.org/abs/2503.00046, research preprint. Adopted: decomposing creative review into explicit dimensions instead of one opaque universal score. Excluded: treating a model score as commercial truth.

## Ecosystem prior art

Reviewed for structure and for failure modes to avoid. No text or code was taken from any of these.

- **NotFair plugin** - https://github.com/nowork-studio/notfair-plugin pinned at `ad0e3b59188d8391a58148e055c589fc27dcadcb`, MIT. Adopted at the structural level only: the separation of audit, creative and management concerns. Excluded: its skill taxonomy and all of its platform guidance.
- **Meta Ads Kit** - https://github.com/TheMattBerman/meta-ads-kit pinned at `dffa0daf6ed1e278481e9408af3be6aaf9709b28`, MIT. Adopted: the case for one cohesive kit rather than many thin skills. Excluded: its creative-monitoring heuristics; the monitor skill inspected there carries numeric performance signals inside instruction prose, which this skill treats strictly as runtime facts.
- **paid-ads-skills** - https://github.com/tjdotwal/paid-ads-skills pinned at `646d3c08aee9f549803da08547c858f27d8846e3`, MIT. Adopted: the observation that creative and reporting concerns belong on one addressable surface. Excluded: its MCP-dependency and write-capable command patterns, since this version is read-only by design.
- **Creatify video-ad-generator** - https://github.com/creatify-ai/video-ad-generator pinned at `d35e249fd956d600731cb6b23499ebe2adfbe7c5`, MIT. Reviewed as a single-file creative skill. Explicitly excluded: it embeds fixed aspect ratios and an impression threshold directly in instruction prose. This skill forbids exactly that pattern and enforces the prohibition with a test.
- **claude-marketing** - https://github.com/thatrebeccarae/claude-marketing pinned at `a8a63ec1341f05ec9c1e9cb52b4edeb14e3bdcba`, MIT. Adopted: packaging by workflow rather than by tool. Excluded: its domain content.
- **ad-angle-miner** - https://github.com/winfred/ad-angle-miner pinned at `1185f1ec198e7215fe8017844b717b05ec81758c`. **No licence file at the repository root**, so it is inspiration-only. Nothing from it was used, adapted or copied.
- **ai-ad-creative-strategist** - https://github.com/bitsandbrainsai/ai-ad-creative-strategist, inspected as ecosystem prior art with no visible repository licence. Inspiration-only. Adopted at the abstract workflow level: separate reference ingestion, abstraction, brand adaptation and human approval. Excluded: repository text, code, prompts, vendor pipeline and autonomous generation.

## Claims deliberately excluded as unverified

Widely repeated ecosystem claims were checked against official sources and could not be confirmed. They are excluded from this skill, and the evidence policy classes them as hypotheses at best:

- Named ad-ranking-system behaviours and the creative-diversity prescriptions attributed to them.
- Share-of-inventory and share-of-impression statistics for particular formats.
- The claim that every creative enhancement is enabled by default; official developer guidance describes per-feature enrolment, and the current state must be read from the creative itself.
- Prescriptions for how many ads belong in an ad set.
- Fixed frequency cutoffs, creative lifespans and refresh cadences.
- Benchmark CTR, CPA or ROAS ranges presented as normal or good.
- The claim that all AI-generated ad creative requires advertiser disclosure. Official sources describe a narrower mandatory-disclosure scope alongside platform-applied labelling, and the current rule must be retrieved rather than recalled.
