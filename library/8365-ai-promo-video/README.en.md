# AI Promo Video Skill | AI 宣传片视频 Skill

<!-- techdou-show:begin -->

[简体中文](README.md)

![AI Promo Video Skill project illustration](.github/readme/techdou-show.webp)

<!-- techdou-show:end -->

Prepare model research, promotional copy, voiceover scripts, and shot-by-shot prompts for an AI-assisted promo video. Save the materials in the project docs so a producer, editor, or generation tool can pick them up.

## When to use it

Plan a brand video, product promo, or digital avatar segment from scratch, or ask for just one stage. Adapt the templates to the actual audience, brand voice, and assets. Use the examples to see how each deliverable is structured.

## Workflow and deliverables

| Stage | Deliverable | Templates and references |
| --- | --- | --- |
| Model research | Verify capabilities, prompt conventions, API details, costs, and limits. Save findings to `docs/promo/00-{model-slug}-调研报告.md`. | [Research report template](references/research-template.md) |
| Promotional copy | Set out positioning, benefits, the main narrative, and the call to action in `docs/promo/01-宣传文案.md`. | [Copy template](assets/copy-template.md) |
| Voiceover script | Prepare versions for the intended channels, mark pauses and emphasis, and map lines to shots in `docs/promo/02-口播稿.md`. | [Voiceover template](assets/voiceover-template.md), [speech segments JSON template](assets/segments-template.json) |
| Shot prompts | Write one prompt per shot, with generation parameters for the chosen model, in `docs/promo/03-{model}-视频prompt.md`. | [Shot prompt template](references/shot-prompt-template.md), [Seedance guide](references/seedance-guide.md) |

After the full workflow, list deliverables, execution order, budget, and open decisions in `docs/promo/README.md`. Cite official documentation or other checkable primary sources, and mark account access or parameters that still need verification.

## Use and handoff

Place the repository in a skills directory your agent supports. The agent selects the appropriate stage using [SKILL.md](SKILL.md). The planning stages deliver documents. For image, speech, avatar, or video generation, use the tools listed in the [execution handoff](SKILL.md#hand-off-to-execution-skills) and check their permissions, upload requirements, and costs.

Example: “Write a 30-second voiceover for a video promoting this tool, then give me a video generation prompt for each shot.”

## License

[MIT](LICENSE)
