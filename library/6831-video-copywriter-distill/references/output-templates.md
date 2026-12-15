# Output Templates

Use these templates when the user wants repeatable deliverables instead of a free-form answer.

## Batch Analysis

```markdown
## Sample Table

| # | Source | Topic | Audience | Hook Type | Structure | CTA | Needs Verification |
|---|---|---|---|---|---|---|---|

## Cross-Sample Findings

- Positioning:
- Audience assumptions:
- Shared hook patterns:
- Shared structure:
- Emotion curve:
- Proof style:
- Conversion logic:
- Anti-patterns:

## Reusable Rules

1.
2.
3.
```

## Style DNA

```markdown
## Style DNA

- Niche:
- Viewer identity:
- Core tension:
- Default stance:
- Sentence rhythm:
- Rhetorical moves:
- Hook library:
- Structure formulas:
- Closing patterns:
- Do-not-copy elements:
- Fact-check boundaries:
```

## Generation Brief

```yaml
target_topic:
target_audience:
platform:
duration_seconds:
similarity_level: medium
conversion_goal:
required_points:
avoid:
facts_provided:
facts_to_verify:
```

## Generated Script Package

```markdown
## Script

[spoken script]

## Variants

- Hook variant A:
- Hook variant B:
- Closing variant:

## Rule Trace

- Formula used:
- Hook type:
- Emotion curve:
- Proof style:
- CTA:
- Needs verification:

## Originality Check

- Distinctive source phrases copied: none / list
- Similarity level: low / medium / high
- Risk notes:
```

## Reusable Prompt

```text
Use $video-copywriter-distill.

Analyze the following transcript samples. Extract reusable hook patterns, structure formulas, rhythm rules, proof style, CTA logic, and anti-patterns. Then generate a new spoken script for:

Target topic:
Target audience:
Platform:
Duration:
Conversion goal:
Similarity level:

Return:
1. Cross-sample style DNA
2. Reusable formula
3. New script
4. Rule trace
5. Needs-verification list
```
