# Children's Public-Welfare Video Skill

An English-first Codex Skill for turning children's public-welfare or educational stories into consistent AI-video production plans.

## What it does

- Defines a stable protagonist, outfit, assistive device, and prop set
- Creates a character-sheet generation prompt
- Creates a complete one-minute master prompt
- Splits the story into four copy-ready 15-second video prompts
- Designs shot changes, handoffs, and continuity safeguards
- Avoids pity-based, label-based, garbled-text, watermark, and character-drift failures
- Keeps narration, dialogue, subtitles, voiceover, and music for post-production

## Use it

Place the repository contents in a Codex Skill directory and invoke:

```text
$childrens-public-welfare-video
```

Provide a character profile, short story, public-welfare or educational message, and any duration or tool constraints.

The default output has ten sections: story understanding, unified character setup, character-sheet prompt, reference-image advice, master prompt, four segment prompts, and post-production advice.

## Language versions

- `SKILL.md` is the English primary version for global users.
- `SKILL.zh-CN.md` is the Chinese reference version. To use it as the active Skill, copy it as `SKILL.md` in the Skill directory.

## Representation principles

For disabled or otherwise special-needs children, focus on agency, interests, abilities, effort, and personality. Do not use ridicule, exclusion, pity, miracle narratives, or out-of-setting recovery.

## License

MIT License.
