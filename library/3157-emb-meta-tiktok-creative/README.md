# EMB Meta + TikTok Creative

Evidence-led Meta (Facebook and Instagram) and TikTok creative operations skill for Codex and Claude Code.

It supports one connected, creative-only system:

- rights-aware customer, competitor-pattern and source research
- advertiser, product, offer, audience-evidence and claim-ledger context
- creative performance diagnosis with delivery and measurement confounds
- multi-format strategy portfolios, planning horizons and production calendars
- grounded concepts, copy, briefs, variation axes and production guidance
- exact static, carousel and catalog-card production packages
- AI-video script, storyboard, literal prompt and provider-request packages
- asset, accessibility, provenance, rights, policy and commercial QA
- experiment planning, result reading and reusable learning entries

The EMB skill itself is deliberately prepare-only: it does not call a generation model or publish, pause, edit, upload, or otherwise mutate a Meta or TikTok ad account. The repository also ships a separate receipt-bound Higgsfield consumer wrapper; it can execute only an exact approved package and is not invoked by the EMB skill. Its preview is local-only; execution pins the tested CLI surface, validates the same payload through non-creating `generate cost`, rejects a result above the approved maximum, then reserves and runs one create call. Volatile platform specifications and policies must be verified from the selected platform's official sources at runtime.

## Install

Clone the repository to a stable local path, then link that canonical copy into the skill directories used by each runtime:

```sh
git clone https://github.com/emrahbilaloglu-ui/emb-meta-tiktok-creative.git ~/CodexSkills/emb-meta-tiktok-creative
ln -s ~/CodexSkills/emb-meta-tiktok-creative ~/.codex/skills/emb-meta-tiktok-creative
ln -s ~/CodexSkills/emb-meta-tiktok-creative ~/.claude/skills/emb-meta-tiktok-creative
```

Do not overwrite an existing path. Inspect it first with `lstat`, `readlink`, or `realpath`.

## Validate

Core validation uses Python 3 and the standard library. `ffprobe` is optional and enables measured
video and audio metadata in `asset_probe.py`. The provider consumer additionally requires its exact
reviewed CLI version and authenticated runtime. The external skill-creator `quick_validate.py`
requires PyYAML in the interpreter that invokes it; the skill itself does not.

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/validate_payload.py --contract diagnosis --input path/to/diagnosis.json
python3 scripts/asset_probe.py path/to/asset.mp4
python3 scripts/generation_gate.py verify --package path/to/production-package.json --receipt path/to/generation-handoff.json
python3 scripts/higgsfield_executor.py preview --package path/to/production-package.json
python3 scripts/higgsfield_executor.py execute --package path/to/production-package.json --receipt path/to/generation-handoff.json
```

The repository includes a per-contract version manifest, thirteen JSON Schema contracts, synthetic evaluation fixtures, semantic validation, paid-generation receipt verification and behavioural guardrail tests.

## Sources and licensing

The implementation is original work. Public sources that influenced its design, their pinned revisions, licence status, and the patterns deliberately excluded are documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

No standalone licence is granted by this repository unless a `LICENSE` file is added.

## Status

Local contract implementation complete; behavioral, provider and live readiness unproven. Skill
release 2.0.0 adds rights-aware research, portfolio planning, exact visual-production and asset
readiness contracts, while hardening diagnosis, human commercial review and the complete video
request. Contract versions are authoritative only through `assets/contracts-manifest.json`.

The public name changed from `emb-meta-creative` to `emb-meta-tiktok-creative` when TikTok creative
research, planning and QA routing became first-class. The one-use generation ledger deliberately
retains its original local state namespace so a rename cannot reopen an already used receipt.

The validator, executor and regression suite are exercised here against synthetic fixtures and fake
runners. Paid Marketing Studio execution on any machine remains blocked until the pinned provider
client and reviewed wrapper are available there, interactive authentication succeeds, and a
read-only current schema and cost check passes. Passing static tests, unrun held-out cases or a
locally valid package do not prove agent behavior, provider obedience, creative quality, platform
approval or ad performance.
