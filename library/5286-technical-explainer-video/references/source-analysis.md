# Source Analysis and Claim Control

Use this reference when the input is a research paper, technical article, mathematical treatment, multiple conflicting sources, or a bundle of figures and notes.

## Build a source inventory

Record each source with a stable local path or URL, title, version/date when known, and its role:

- primary technical authority;
- supplementary explanation;
- implementation evidence;
- visual reference;
- user-authored constraints or corrections.

Prefer the primary paper or official implementation for architecture facts. A blog or reference video may explain intent but should not silently override the primary source.

## Construct a claim ledger

Use a compact document such as `notes/claims.md` with entries like:

```text
C07 — Router chooses top-k experts per token
Status: supported
Source: paper.pdf §3.2, Eq. 4, p. 7
Exact statement: ...
Teaching simplification: demonstrate four experts and top-2 before showing full scale
Risk: production system also includes capacity constraints; mention before generalizing
Used in scenes: S04, S05
```

Useful statuses are `supported`, `derived`, `interpretation`, `uncertain`, and `excluded`.

For quantitative claims, retain units, conditions, dataset/split, training versus inference context, and whether a number is exact, rounded, or illustrative. Never combine numbers from incompatible model variants.

## Verify equations and algorithms

- Re-derive short algebraic transitions and record skipped assumptions.
- Numerically spot-check formulas on a small example where possible.
- Check tensor dimensions through every displayed transformation.
- Trace algorithms by hand or with a tiny script before animating them.
- Distinguish notation introduced by the paper from notation introduced for the video.
- Do not imply causality from an ablation or correlation unless the source supports it.

For mathematical proofs, identify the theorem’s hypotheses, the exact conclusion, the key lemma or invariant, and any excluded boundary cases. If the full proof is unsuitable for the target audience, say which portion is intuition and which portion is formal.

## Decide what to omit

Omit detail when it does not support the learning outcome, but do not remove a condition that makes the claim false. Typical safe compression includes repeated layer detail, exhaustive benchmark tables, and implementation boilerplate. Typical unsafe compression includes dropping normalization, masking, sign conditions, convergence assumptions, or training/inference distinctions that alter the mechanism.

## Handle source figures

Inspect figures at readable resolution and read their captions. Recreate technical diagrams with original geometry and labels when possible so they can be animated consistently. If a supplied figure must appear directly, preserve its meaning and attribution and avoid presenting it as an original reconstruction.

## Resolve ambiguity

When sources conflict:

1. compare version dates and model variants;
2. prefer the primary or official source for factual claims;
3. test against code or dimensions when feasible;
4. keep the disputed detail out of the main narration if it is not essential;
5. disclose unresolved uncertainty in the project note.

Do not ask the user to arbitrate a minor ambiguity that can be safely scoped out. Ask only when the choice changes the requested conclusion or video’s central message.
