---
name: motion-docs
description: Find and use Mome Flow repository documentation, case recipes, AE fundamentals, scripts, and examples before implementing or explaining a Mome Flow workflow.
---

# Motion Docs

Use this to locate the right Mome Flow source of truth before acting.

## Main Sources

| Need | Read |
|---|---|
| AE execution contract and pitfalls | `skill/SKILL.md` |
| First-time user explanation | `ONBOARDING.md` or `新手指引.md` |
| AE UI concepts and shortcuts | `docs/AE_FUNDAMENTALS.md` |
| Motion specs and easing references | `docs/MOTION_SPECS_REFERENCES.md` |
| Color and style references | `docs/COLOR_SPECS_REFERENCES.md` |
| Case format | `docs/CASE_LIBRARY_STANDARD.md` |

## Search First

Use `rg` before guessing:

```bash
rg "keyword" .
rg --files cases
rg --files ae_scripts
```

Search by:

- user-visible symptom
- layer/control name
- effect name
- reference project name
- motion pattern: slider, orbit, card, grid, liquid, dissolve, relay

## Case Library

For repeated requests, prefer a proven case:

```text
cases/text-animation/
cases/shape-animation/
cases/ui-animation/
cases/transitions/
cases/effects/
```

If a case has `PROMPT_TEMPLATE.md`, use it to collect missing parameters. If it only has `RECIPE.md`, read it as guidance and adapt to the current brief.

## Documentation Rule

Do not quote the internal `skill/SKILL.md` to end users. Use `ONBOARDING.md` or `新手指引.md` for user-facing explanations.
