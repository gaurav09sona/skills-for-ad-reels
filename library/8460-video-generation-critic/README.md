# Video Generation Critic

An agent skill for ranking short AI-generated video candidates against a base prompt, diagnosing objective failures, and writing one focused prompt repair for the next generation attempt.

## What this skill does

This skill helps review Veo-style 4-8 second clips after generation. Given a base prompt and one or more candidate videos, it:

1. Infers the intended shot contract from the prompt
2. Reviews each candidate for objective usability before taste
3. Flags failures such as identity drift, wrong speaker, missing action/dialogue, unwanted cuts, morphing, and unreadable framing
4. Ranks the candidates even when all are flawed
5. Recommends whether to keep, edit, regenerate once, or split the shot
6. Writes one minimal repaired prompt that preserves what worked

## Skill structure

```text
video-generation-critic/
├── SKILL.md
├── agents/
│   └── openai.yaml
└── references/
    └── examples-and-output.md
```

## How to use

Invoke the skill with a base generation prompt and one or more generated video candidates:

```text
Use $video-generation-critic.

Base prompt:
Medium close-up of a rugged Viking founder speaking directly to camera...

Videos:
take_01.mp4
take_02.mp4
take_03.mp4
take_04.mp4
```

The skill assumes the executing model can inspect video directly. It does not include extraction scripts or local evaluation models in this first version.

## Status

v0.1 - Initial lean version focused on candidate ranking, objective critique, and one prompt repair.

## License

MIT
