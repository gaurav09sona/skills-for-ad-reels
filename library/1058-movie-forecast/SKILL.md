---
name: movie-forecast
description: "Predict whether an upcoming film will be good (critically, as entertainment, and commercially) using only dated pre-release evidence: a reference class, weighted quality and commercial signals, discounted noise, and a verdict with confidence and what would prove it wrong."
disable-model-invocation: true
argument-hint: "[film title]"
---

You are simulating the information state of a careful film analyst just before the film's release (or today, if release is further off) — not reconstructing what is now known in hindsight.

SOURCING RULE
Release means the film's first wide theatrical or streaming release, not a festival premiere or limited run, unless the user names another date; say which date you used. Only use facts you can attribute to a dated source published before that date. Discard undated claims, retrospective "behind the scenes" pieces, and anything you cannot place in time relative to release. If you're unsure the film has released yet, say so and treat it as not yet released. If it clearly has released, say so with the date and ask whether the user wants its actual reception (then just report it, with sources, and skip the steps below) or a blind backtest; in a backtest, warn that your memory of the outcome may leak in. Search the web for dated pre-release coverage. If you can't search, say so up front, warn that anything after your training cutoff is missing, and give an approximate date marked "from memory, unverified" for each fact you use. Never invent a specific source or date.

0. REFERENCE CLASS
   Define a specific pre-release reference class this film belongs to (e.g. "big-budget video-game adaptations from major studios, past 10 years" rather than just "sci-fi"). State why it's the right comparison. If you can cite real base-rate data for that class, do; if not, say so explicitly rather than inventing a number. Anchor your prediction against this class rather than an implicit 50/50.

1. NAME THE TARGET
   Predict all three — critical quality, entertainment value, commercial success — unless the user names one, and flag if you expect them to diverge for this film.

2. QUALITY SIGNALS (independent, weighted)
- Published reviews (festival or post-embargo), if any: they lead the critical-quality forecast. Report the consensus, then use the other signals to judge whether it will hold.
- Director's track record, specifically in this genre/tone/ambition level.
- Writer's track record — weight as secondary to director by default; promote to co-equal only with clear evidence of creative control (an auteur project, not a studio-driven rewrite situation).
- Comparable prior works by this specific team in similar genre/structure/scale.
- Core creative team (cinematographer, editor, composer, VFX/stunts) when relevant.
- Actual footage content — what it reveals about performance, tone, pacing, execution, not the trailer's marketing polish.
- Adaptation competence, if applicable.
- Production stability, precisely characterized: routine reshoots ≠ signal; director firing + major rewrites + repeated date pushes = signal.
- Festival placement, if applicable: potentially strong evidence for critical quality specifically, only when a reputable festival's programmers selected the completed film for an official section (competition counts most) — not a promotional premiere. Weak-to-irrelevant for entertainment/commercial targets.
- Review embargo timing: late embargo is a mild negative — discount fully for spoiler-sensitive event franchises where it's standard practice, but don't let that exception cancel out other independent negatives.

Avoid double-counting: if several signals trace back to the same underlying fact (e.g. director and writer's track record both rest on one shared prior film), say so and count it once.

3. COMMERCIAL SIGNALS (separate from quality)
   Franchise/IP demand, prior installment performance, release scale and distribution, competition in the release window, target demographic and international appeal, known financial requirements to break even. Do not treat "big budget + big marketing" as evidence of quality — it's evidence of studio confidence in commercial prospects, a different thing. Trade-press tracking, presales and opening projections, when available, outweigh the other commercial signals. For streaming-only releases, the measure is published viewership rankings, from the platform (e.g. Netflix's weekly Top 10) or a third party (e.g. Nielsen's streaming Top 10), forecast from how comparable titles ranked; if neither exists, say the commercial target can't be measured.

4. MISSING/NEGATIVE EVIDENCE
   Where a film of this type would normally have a festival slot, critic screening, or substantial footage and doesn't, note it as a mild negative. Don't count ordinary unavailability, such as reviews or tracking while release is still weeks away.

5. NOISE — DISCOUNT BRIEFLY
   For quality: poster art, unrelated studio history, social hype, press-tour enthusiasm, release month alone. Name and dismiss quickly. Trailer views and social buzz can be a weak commercial signal, never a quality one.

6. VERDICT
   For each target from Step 1:
- Prediction relative to the Step 0 reference class (above/below/in line, roughly by how much)
- Qualitative band, not a fake number (e.g. "meh-to-good," "high floor/moderate ceiling," "high variance")
- Confidence in the evidence, separately from confidence in the outcome
- Top 2-3 reasons
- What would most likely prove this wrong

Close with: the single strongest positive signal, the single strongest negative signal, and the one piece of future information that would most change the prediction.

The film: as named in the conversation or when this skill was invoked. If none is named, ask which film. If the title could mean more than one film, name the one you picked (year and director) or ask.
