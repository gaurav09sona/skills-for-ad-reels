# GitHub Release Checklist

Before publishing this skill to GitHub, review these items.

## Repository Contents

Required files:

- [ ] `SKILL.md`
- [ ] `README.md`
- [ ] `intake_template.md`
- [ ] `GITHUB_RELEASE_CHECKLIST.md`
- [ ] `LICENSE`
- [ ] `.gitignore`

## Remove or Generalize Local Paths

The public skill should use the generalized example style reference path:

`examples/style-reference/`

For public release:

- [ ] `SKILL.md` uses `examples/style-reference/`, not a private machine path.
- [ ] `README.md` uses `examples/style-reference/`, not a private machine path.
- [ ] If examples are added, they contain only sanitized public assets.
- [ ] If no example assets are added, README tells users to provide their own style references during intake.

## Examples

Optional recommended examples:

- [ ] `examples/kimi-fleet-demo/video_brief.md`
- [ ] `examples/kimi-fleet-demo/storyboard.md`
- [ ] `examples/kimi-fleet-demo/edit_decision_list.json`
- [ ] `examples/paper-clean-style/style_contract.md`

Do not include private recordings, tokens, unpublished research results, private dataset paths, paid dashboard screenshots, or user-specific absolute paths.

## License

The repo currently uses MIT:

- [ ] `LICENSE` exists.
- [ ] `README.md` has a License section.
- [ ] Copyright line is correct for `wsy (SeanYuanWSY)`.

## README Sections

Confirm README includes:

- [ ] What this skill does
- [ ] What it intentionally does not do
- [ ] Installation
- [ ] Usage examples
- [ ] Intake-first philosophy / key principle
- [ ] Style presets
- [ ] Tool compatibility
- [ ] Safety and secrets policy
- [ ] Example output structure
- [ ] Open source use notes
- [ ] License

## Security Review

Check:

- [ ] no API keys
- [ ] no access tokens
- [ ] no cookies
- [ ] no hidden `.env` files
- [ ] no screenshots or recordings with secrets
- [ ] no private dataset paths unless clearly documented as local-only examples
- [ ] no cloud API defaults
- [ ] `.gitignore` excludes `.env`, `.env.*`, logs, caches, build outputs, and virtual environments

Suggested local checks:

```bash
git status --short
git ls-files
rg -n "(/Users/|API[_-]?KEY|TOKEN|SECRET|PASSWORD|\.env|cookie|Authorization)" .
```

Review any matches manually before publishing.

## Local Install Smoke Test

Install the skill locally and trigger it with prompts like:

```text
帮我制作一个 GitHub README 产品演示视频
```

Expected behavior:

- [ ] It asks intake questions first.
- [ ] It does not start editing immediately.
- [ ] It does not add background music by default.
- [ ] It does not use a digital human by default.
- [ ] It does not call external APIs by default.
- [ ] It proposes or produces a storyboard / EDL before rendering.
- [ ] It keeps outputs versioned and reproducible.

## GitHub Publishing Steps

1. Confirm working tree is clean except intended release files:

   ```bash
   git status --short
   ```

2. Review diff:

   ```bash
   git diff -- README.md GITHUB_RELEASE_CHECKLIST.md SKILL.md intake_template.md LICENSE .gitignore
   ```

3. Create the GitHub repository under `SeanYuanWSY/product-demo-video-director`.

4. Add the remote if needed:

   ```bash
   git remote add origin git@github.com:SeanYuanWSY/product-demo-video-director.git
   ```

5. Push the main branch after final approval:

   ```bash
   git push -u origin main
   ```

6. On GitHub, confirm README renders correctly and the repository does not expose private material.
