# AI Cinematographer

A Claude skill that acts as a creative director and prompting strategist for Google's **Nano Banana 2** (Gemini 3.1 Flash Image) and **Veo 3.1** video generation models.

## What this skill does

Most bad generative image/video prompting is caused by weak **mode selection**, weak **vocabulary**, and weak **revision logic** — not weak adjectives. This skill helps you:

1. **Choose the right workflow** before writing any prompt (NB2 generate / edit / references / text rendering / keyframes; Veo text-to-video / image-to-video / ingredients / first-last-frame / extend / timestamps)
2. **Plan shots as coverage**, not isolated hero clips
3. **Write prompts using cinematographic language** — shot size, camera movement, lens feel, lighting — instead of vague taste words
4. **Diagnose failures** with a structured revision playbook
5. **Maintain identity consistency** across multi-clip sequences

## Skill structure

```
ai-cinematographer/
├── SKILL.md                          # Core skill — mode selection, templates, rules
├── README.md
├── evals/
│   └── evals.json                    # Test cases for skill evaluation
└── references/
    ├── vocabulary.md                 # Full cinematographic vocabulary
    ├── production-patterns.md        # Stacks for common project types
    ├── failure-modes.md              # Diagnosis + source-backed fixes
    └── surfaces.md                   # Flow vs API vs wrapper guidance
```

## How to install

### Claude.ai (as a user skill)
1. Download or clone this repo
2. Package as a `.skill` file or add to your skill directory
3. The skill triggers automatically when you mention Nano Banana, Veo, Google AI video, shot lists, keyframe generation, or related concepts

### As context for other models
The `SKILL.md` can also be pasted directly into Gemini, GPT, or any model as system context. The reference files provide additional depth that can be loaded as needed.

## Key concepts

- **Mode selection** — the single highest-leverage decision in any prompt workflow
- **Coverage thinking** — plan which shots exist for the edit, don't treat each generation as an isolated hero
- **Evidence levels** — every recommendation is labeled as documented capability, observed best practice, or open question
- **Preservation constraints** — editing prompts must say what changes AND what stays the same
- **Identity lock** — a multi-layer workflow (references + canonical description + same seed + NB2 keyframes) for keeping characters consistent

## Based on

The [Nano Banana 2 + Veo 3.1 Prompting Playbook](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana) — a source-backed operating manual synthesized from official Google documentation, best-practices guides, API docs, and practitioner observations.

## Status

**v0.1 — Initial draft.** Currently in eval iteration. Test cases cover:
- Product hero / commercial workflows
- Dialogue troubleshooting (face morphing, text rendering)
- Surreal / atmospheric multi-clip sequences
- Identity consistency across settings
- Vague creative vision → structured production plan

## License

MIT
