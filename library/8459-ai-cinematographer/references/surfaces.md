# Surface-Specific Guidance — Flow vs API vs Wrappers

Read this file when the user mentions which surface they're working in, or when a feature
seems missing and it might be surface-specific.

---

## The most important rule

**Surface differences change workflow advice.** Before blaming the prompt, ask whether the
issue comes from: the model, the surface, the wrapper defaults, or the workflow chosen.

---

## Google Flow

Flow is a filmmaking workspace built around Veo, Imagen, and Gemini. As of February 2026,
it has Nano Banana built directly into the core experience — you can generate/edit images
and immediately use them as frames or ingredients for Veo without leaving the product.

### Critical Flow rule

**Do not assume Flow's feature matrix equals the raw Veo 3.1 API feature matrix.** Flow can
auto-switch to Veo 2 to complete requests when a feature isn't supported on Veo 3.1 in Flow.
A limitation in Flow may be a surface limitation, not a fundamental Veo 3.1 limitation.

### Flow feature matrix (as of March 2026)

| Feature | Veo 3.1 Fast | Veo 3.1 Quality | Aspect ratios |
|---------|-------------|-----------------|---------------|
| Text to Video | Supported | Supported | 16:9, 9:16 |
| Frames to Video (first frame) | Supported | Supported | 16:9, 9:16 |
| Frames to Video (first + last) | Supported | Supported | 16:9, 9:16 |
| Ingredients to Video | Supported | **Not supported** | 16:9, 9:16 |
| Extend | Supported | Supported | **Landscape only** |
| Camera Control | **Not supported** | **Not supported** | — |

### When Flow is the better choice

- **Visual iteration speed** — generate, inspect, tweak, reuse in one place
- **Asset library / scene building** — collections, easy referencing, image → video pipeline
- **In-surface editing** — lasso edits, drawing edits, insert/remove object, NL modifications
- **Longer establishing shots** — extend workflow for shots lasting a minute or more

### Flow-specific advice

- Always check the **active model** before generating
- Use Nano Banana directly inside Flow for creating ingredients and first frames quickly
- If a feature seems missing, check the Flow model/feature matrix before assuming the model can't do it
- Bias toward visual workflow design — think in assets, frames, ingredients, and scene assembly

---

## Gemini API / Vertex AI

The programmatic interface with explicit control over parameters.

### API capabilities (Veo 3.1)

Both Veo 3.1 Generate and Veo 3.1 Fast support:
- Text-to-video
- Image-to-video
- Reference-image workflows
- First/last-frame generation
- Extension (from final second of previous clip, up to 20 extensions)

### Documented parameters
- **Duration:** 4s, 6s, 8s
- **Resolution:** 720p, 1080p, 4k (8s may be required for some resolutions)
- **Reference images:** up to 3
- **Seed:** helps consistency but does not guarantee deterministic output
- **Prompt rewriter:** cannot be disabled for Veo 3/3.1

### When API/Vertex is the better choice

- **Explicit parameter control** — duration, resolution, seed, feature mode
- **Repeatable pipelines** — automation, batch generation, product integration
- **Clearer access to raw capabilities** without Flow's product-layer feature gating
- **Enterprise workflows** — quotas, endpoints, model IDs

### API-specific advice

- Encode process into reusable prompt + settings templates
- Exploit explicit support for references, first/last-frame, extension, seeds, resolution
- Treat API docs as the ground truth for what Veo 3.1 can actually do

---

## Wrappers (fal.ai, Flora, etc.)

Third-party surfaces that expose Veo through simpler endpoints.

### What wrappers typically expose

fal.ai, for example, splits into separate endpoints:
- text-to-video
- image-to-video
- first/last-frame-to-video

### Typical wrapper parameters (fal.ai example)
- `duration`: 4s, 6s, 8s
- `aspect_ratio`: 16:9, 9:16
- `resolution`: 720p, 1080p, 4k
- `seed`: for consistency
- `generate_audio`: toggle
- `negative_prompt`: available
- `auto_fix`: wrapper-side prompt fixing
- `safety_tolerance`: adjustable

### When wrappers are the better choice

- **Speed of setup** and app integration
- **Simpler API surface** than raw Vertex
- **Prototyping** when you want to move fast

### Critical wrapper rules

**Never assume parity.** Verify mode-by-mode:
1. Which Veo model/version is actually underneath?
2. Which modes are exposed right now?
3. Which defaults does the wrapper set for duration, aspect ratio, prompt fixing, audio, safety?
4. Does the wrapper expose the same feature on both "fast" and "quality" variants?

Wrappers may:
- Expose only a subset of Google's capabilities
- Rename concepts
- Set different defaults
- Add wrapper-side behaviors like prompt auto-fixing

**Many "prompt issues" are actually wrapper-surface issues.** Check defaults before debugging prompts.

---

## Decision summary

| Priority | Best surface |
|----------|-------------|
| Creative exploration, editorial iteration | Flow |
| Explicit parameter control, programmatic pipelines | API / Vertex |
| Speed of setup, app integration | Wrappers |
| Need a feature Flow doesn't support on 3.1 | API / Vertex |
| Need to verify if limitation is model vs surface | Check API docs |
