# Generation Rubric

Use this rubric before returning generated scripts.

## Required Checks

1. Hook: the first 3-8 seconds create contrast, curiosity, or pain.
2. Spoken rhythm: sentences are short enough to read aloud naturally.
3. Structure match: the draft follows the distilled formula from the sample corpus.
4. Originality: no distinctive source lines, rare metaphors, or signature catchphrases are copied.
5. Evidence: factual claims are either provided by the user or marked for verification.
6. Platform fit: the script fits the requested platform and duration.
7. Conversion clarity: the close tells the viewer what to think, feel, or do.

## Similarity Control

- High similarity: keep structure, pacing, audience pressure, and argument order.
- Medium similarity: keep hook type and emotional curve, change examples and phrasing.
- Low similarity: keep only the strategic frame and topic map.

Default to medium similarity unless the user asks otherwise.

## Draft Format

For normal generation, return:

```markdown
## Script

[spoken script]

## Rule Trace

- Hook:
- Structure:
- Rhythm:
- CTA:
- Needs verification:
```

When the user asks for final copy only, return only the script.
