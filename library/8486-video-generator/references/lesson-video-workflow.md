# High-School Lesson Video Workflow

Use this reference when generating automatic problem-explanation videos for high-school subjects.

## Content Pass

1. Restate the problem in plain language.
2. Identify the target concept and prerequisite knowledge.
3. Solve the problem privately first; then write the public explanation.
4. Split the explanation into 4-8 slides for a 60-180 second video.
5. Put one idea per slide. Avoid dense paragraphs on screen.
6. End with the final answer, common mistake, or memory hook.

## Subject Guidance

Math:

- Show the known quantities, target quantity, and method.
- Write transformations step by step.
- Keep equations short enough to fit on a vertical phone screen.
- State domain restrictions, sign choices, and rounding rules when relevant.

Physics:

- Start with a diagram or situation summary.
- List known values with units.
- Choose the formula and explain why it applies.
- Track units through substitution.
- State assumptions such as frictionless surface, constant acceleration, or ideal circuit.

Biology:

- Define terms before using them.
- Explain mechanisms in cause-effect order.
- Use labeled process steps for pathways, heredity, evolution, ecology, and physiology.
- Avoid overclaiming. If a detail depends on curriculum version or organism context, say so.

Chemistry:

- Balance equations before calculations.
- Track moles, mass, concentration, volume, and limiting reagent clearly.
- State reaction conditions when they matter.
- For organic chemistry, name the functional group and reaction type.

## Video Structure

Recommended 90-second structure:

1. Hook/problem restatement, 6-10 seconds.
2. Key concept, 8-15 seconds.
3. Step 1 setup, 10-20 seconds.
4. Step 2 calculation or mechanism, 15-25 seconds.
5. Step 3 conclusion, 10-20 seconds.
6. Final answer/common mistake, 8-15 seconds.

## Visual Style

- Prefer 9:16 vertical videos for short-form platforms.
- Use a clean teaching-board style: title, problem box, steps, formula box, answer box.
- Keep visual text concise; narration carries the detailed explanation.
- Use diagrams generated with Pillow, matplotlib, or manim when a visual relationship matters.
- Avoid generated decorative images for exact scientific content unless the image is verified.

## Free/Open Tooling

Default stack:

- `ffmpeg` or `imageio-ffmpeg` for video assembly.
- `Pillow` for slide image rendering.
- `pyttsx3` for local TTS when available.
- `edge-tts` for free online neural narration when the user wants a more natural voice.
- `matplotlib` for charts, coordinate systems, forces, genetics diagrams, and simple biological processes.

Advanced optional stack:

- `manim` for mathematical animations.
- `sympy` for checking algebra and generating exact symbolic steps.
- `piper` for local neural TTS when the user already has voice models.
- Local Stable Diffusion only for non-critical illustrative backgrounds; do not use it for diagrams that must be scientifically exact.

## Accuracy Checklist

- The problem statement is preserved.
- The final answer is consistent with the derivation.
- Units and significant figures are handled when relevant.
- Slide text and narration do not contradict each other.
- No paid or proprietary hosted video generation service is required.
