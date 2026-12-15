# Director principles

The LLM is the sole editor. Use these principles while authoring `director_timeline.json`; local code never applies them automatically.

- Read the entire relevant material catalog before committing to a sequence.
- Build a narrative arc across intro, development, climax, and ending rather than sorting by filename or duration.
- Use beats, downbeats, sections, and energy as evidence, not as a command to cut on every beat.
- Choose cut density deliberately. A beat-aligned cut may span several beats when the image deserves time.
- Preserve action continuity, screen direction, character identity, shot-size contrast, and visual variety.
- Put major reveals, impacts, transformations, and emotionally decisive shots on musically meaningful events.
- Honor the user's source policy: use `whole_clip` when they forbid source cutting; use `range` only when source cutting is allowed.
- Keep each variant's clip IDs unique unless the user explicitly approves repeats.
- Treat compiler diagnostics as constraint feedback. Revise the director timeline; do not delegate creative decisions to an ad hoc algorithm.
