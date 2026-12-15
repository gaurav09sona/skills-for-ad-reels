# product-demo-video-director

Interactive director workflow for product demo videos, CLI demos, research demos, and agent workflow videos.

This skill is a director layer, not a single rendering engine. It starts with a structured intake, then creates a style contract, storyboard, edit decision list, production plan, render scripts, and validation report.

## Default Use Case

The default audience is technical: developers, researchers, reviewers, advisors, or open-source users.

The default visual reference for paper-clean-style research/product demos is:

`examples/style-reference/`

Users can provide their own sanitized reference images there, or point the agent to a private local reference during intake.

That reference means:

- restrained visuals
- white or light backgrounds
- high information density
- thin lines
- readable evidence
- no unnecessary cinematic decoration

## Key Principle

Do not start cutting or rendering immediately.

First ask questions about:

- goal
- platform
- audience
- duration
- source materials
- style preset
- captions
- voiceover
- avatar
- music
- external API permission
- output versions
- validation criteria

## Presets

- `paper_clean`: paper-grade, white-background, evidence-first demos
- `cli_product`: CLI-focused product workflow videos
- `launch_minimal`: restrained launch videos
- `social_punchy`: short social-first clips
- `documentary`: sparse narration, serious technical proof
- `explainer_animated`: Manim/Remotion-style system explanations

## Tool Layers

This skill can direct other tools instead of replacing them:

- `ffmpeg`: media probing, trimming, encoding, audio/video muxing
- `MoviePy`: readable Python editing scripts
- `Playwright` / `ui-demo`: UI recording
- `Remotion`: composited UI, captions, animated title cards
- `HTML-to-video`: lightweight agent-friendly visual prototypes
- `Manim`: technical explainers, graphs, state transitions
- `VideoDB`: optional video understanding and cloud timeline operations
- TTS/avatar APIs: optional only with explicit permission

## Safety

- No default background music.
- No default full-time digital human.
- No external API calls without permission.
- No secret persistence in files or logs.
- No overwriting earlier renders.
- Always validate final output.

## Expected Artifacts

A well-run project should produce:

```text
video_project/
  00_brief/video_brief.md
  00_brief/style_contract.md
  01_sources/
  02_storyboard/storyboard.md
  02_storyboard/edit_decision_list.json
  03_build_scripts/assemble_v1.py
  04_renders/v1_complete.mp4
  05_validation/validation_report.md
  06_assets/
```

## Installation

This repository is a local agent skill. It does not install a renderer by itself; it gives the agent a repeatable workflow for intake, storyboard, production, and validation.

1. Clone the repository:

   ```bash
   git clone https://github.com/SeanYuanWSY/product-demo-video-director.git
   ```

2. Copy or symlink the skill into your agent skills directory:

   ```bash
   mkdir -p ~/.agents/skills
   cp -R product-demo-video-director ~/.agents/skills/
   ```

   Or keep the clone updateable with a symlink:

   ```bash
   mkdir -p ~/.agents/skills
   ln -s "$(pwd)/product-demo-video-director" ~/.agents/skills/product-demo-video-director
   ```

3. Confirm the installed directory contains:

   ```text
   SKILL.md
   README.md
   intake_template.md
   GITHUB_RELEASE_CHECKLIST.md
   LICENSE
   ```

4. Restart or reload your agent CLI if it caches skills.

5. Trigger the skill with a prompt such as:

   ```text
   帮我制作一个 GitHub README 产品演示视频
   ```

Expected behavior: the agent should start with creative intake questions and should not immediately record, edit, render, add music, add an avatar, or call external APIs.

## Usage Examples

```text
Make a GitHub README demo video for my CLI tool.
```

Uses the `cli_product` or `launch_minimal` direction after intake.

```text
Create a paper supplement video from these experiment figures.
```

Uses the `paper_clean` direction by default for research clarity.

```text
Turn this screen recording into a 60-second release clip.
```

Audits the source material, checks for sensitive information, drafts a storyboard and EDL, then produces versioned outputs only after the plan is clear.

## What This Skill Does

- Runs a structured intake before recording, editing, rendering, TTS, music, avatar, or external API calls.
- Chooses a style preset based on platform, audience, duration, source materials, and validation criteria.
- Produces a style contract, storyboard, edit decision list, production plan, render scripts, and validation report.
- Directs compatible tools such as `ffmpeg`, `MoviePy`, `Playwright`, `Remotion`, `HTML-to-video`, `Manim`, and optional TTS/avatar APIs.
- Keeps outputs versioned and reproducible.

## What This Skill Does Not Do

- It is not a single built-in renderer or video-generation model.
- It does not default to background music, a full-time digital human, or paid/cloud APIs.
- It does not overwrite earlier renders.
- It does not permit secrets in screenshots, videos, captions, logs, filenames, scripts, or README text.

## Open Source Use

This skill is safe to fork and adapt for other demo-video workflows. Public forks should:

- replace `examples/style-reference/` with sanitized public references, or document that users should provide their own references during intake
- keep private recordings, unpublished research data, API keys, tokens, cookies, and paid dashboard screenshots out of the repository
- preserve the intake-first rule so the skill does not trigger expensive, destructive, or external actions without user approval
- keep generated renders out of git unless they are intentionally small examples

## License

Released under the MIT License. See `LICENSE` for the full license text.

## Status

Initial version. Reviewed for GitHub release.
