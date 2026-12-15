# Creative brief playbook

Use this **before** opening a model-specific file in `prompting/prompt-library/`.

## 1. Capture the marketing intent (ask the user)

- **Audience:** Who is this for? (one sentence)
- **Job to be done:** What should the viewer feel or do after watching?
- **Offer / proof:** Product name, one concrete benefit, optional social proof.
- **Hook:** First 1–2 seconds—pattern interrupt, curiosity, or relatable moment.
- **CTA:** Exact words if spoken or on-screen (e.g. “Shop the drop,” “Book a demo”).
- **Constraints:** Length, aspect ratio, banned topics, brand words to avoid.

## 2. Turn intent into a single coherent prompt

- Prefer **one paragraph** of clear direction over a bag of keywords.
- Name the **subject**, **setting**, **camera / motion**, **lighting**, **style**, and **audio mood** when the model supports audio (per vendor guide).
- If the user gave a vague adjective (“premium,” “fun”), **translate** into visual specifics (materials, wardrobe, locations, pace).

## 3. Map the brief to a model

1. Pick the **flow and model** with the `SKILL.md` decision tree, then look up the provider's model id in [PROVIDERS.md](../../../PROVIDERS.md).
2. Open the matching **`prompting/prompt-library/*.md`** (Seedance, Veo 3.1, Kling, Sora 2, Nano Banana…) and align wording with that vendor's guide (linked in each file).
3. Gather the inputs the flow needs: product photo, person photo, style references, voice clip.

## 4. Merge with project memory

If `MASTER_CONTEXT.md` (repo root) lists brand voice, banned phrases, or winning prompts, **prefer those** over generic templates.

## 5. Quality check before sending

- [ ] Every input the model needs is ready (PROVIDERS.md lists each model's inputs and limits).
- [ ] Prompt matches the **vendor guide style** for the chosen model.
- [ ] No secrets in the request body (only IDs and creative text).
- [ ] User confirmed aspect ratio and duration against the model's allowed values.
