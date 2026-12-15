---
id: platform.tiktok-content
name: TikTok Content Playbook
version: 1.1.0
status: stable
description: Plan a TikTok content strategy — native short-form video, hooks, trends/sounds, series, cadence and community — that fits the platform authentically.
category: platform-playbooks
sub_category: tiktok
industries: [common, saas, ecommerce, real-estate, retail]
business_models: [b2c, d2c, b2b2c, b2b]
funnel_stages: [awareness, consideration]
objectives: [maximise-reach, build-audience]
risk_level: low
execution_mode: planning
human_approval_required: false
estimated_duration: hours-to-days
required_inputs: [brand-goal, audience]
optional_inputs: [existing-performance, competitors, creators]
outputs: [tiktok-strategy, content-formats-and-hooks, cadence-and-trend-plan]
related_skills: [content-production.short-form-video-script, content-production.ugc-brief, organic-social.social-hook-generation]
resources: [marketing://channels/catalogue]
mcp_prompts: [social_calendar]
data_sensitivity: internal
pii_expected: false
external_side_effects: false
cost_implication: false
last_reviewed: "2026-10-24"
maintainers: [mypsbots]
tags: [tiktok, short-form, platform]
---

## Overview

Defines a TikTok strategy: native, entertaining/educational short-form video; strong 1–3s hooks;
authentic use of trends/sounds; repeatable series; posting cadence; and community engagement — with
a native, non-salesy tone.

## Business purpose

TikTok offers outsized organic reach to non-followers via the For You feed; native, hook-driven
content wins discovery.

## When to use / when not to use

- **Use** to plan an organic TikTok presence.
- **Do not use** overly polished ads-as-content, misused sounds, or undisclosed promotions.

## Inputs

### Required
- Brand goal, audience.

### Optional
- Existing performance, competitors, creators.

## Outputs

- A **TikTok strategy** (goal → content angles).
- **Content formats and hooks** (series, trends, educational, UGC).
- A **cadence and trend plan** (frequency, sound/trend monitoring).

## Methodology

1. Define the audience and a native, authentic brand voice.
2. Build repeatable content formats/series around value and entertainment.
3. Engineer strong 1–3s hooks for every video.
4. Participate in relevant trends/sounds authentically and quickly.
5. Set a high, sustainable cadence; engage comments; iterate on hook/retention data.

## Decision rules

- Native and authentic over polished ads.
- Hook in the first seconds; sound-on culture but caption too.
- Use only licensed/available sounds; disclose ads.

## Quality checklist

- [ ] Native formats/series + strong hooks.
- [ ] Trend approach + cadence.
- [ ] Community engagement plan.

## Compliance checklist

- [ ] Disclose partnerships; sound/music rights.
- [ ] Community guidelines; no misleading claims.

## Failure conditions and escalation

- Missing goal/audience → `insufficient_data`.

## Examples

- **SaaS:** relatable "day in the workflow" + tips.
- **E-commerce:** demos, UGC, trend-jacking products.
- **Real estate:** quick tours + market tips.
- **Retail:** trends, hauls, behind-the-scenes.

## KPIs and metrics

Reach/FYP views, hook rate, completion, shares/saves, follower growth.

## Related skills

`content-production.short-form-video-script`, `content-production.ugc-brief`,
`organic-social.social-hook-generation`.

## MCP mappings

- Resources: `marketing://channels/catalogue`
- Prompts: `social_calendar`
- Tools: `marketing_get_skill`

## 2026 source-pack update

<!-- source-pack:tiktok-growth -->
### From `tiktok-growth` (Social Media Skills 1.0.1, MIT, Frank Heijdenrijk)

# TikTok Growth

This is the TikTok-specific **growth system** — not a content skill. It diagnoses *where* growth is
stuck and routes to the skills that fix it, on top of how TikTok actually distributes content in
2026. Don't carry over Instagram assumptions; TikTok is a different machine.

Three truths shape everything:

1. **TikTok is an interest graph, not a social graph.** Follower count is **not a ranking factor** —
   every video is tested on a cold audience, and ~70–80% of the FYP is non-followers. **You don't
   grow by accumulating followers for reach.**
2. **Completion + rewatch win.** The top signal is **completion rate (aim ~70%+)**, then
   **rewatches/loops**; likes are the weakest. The first ~1 second decides everything.
3. **Search and volume are growth pillars.** TikTok is a search engine (evergreen discovery), and
   each post is a cheap **at-bat** — consistency + reading patterns beats one-off luck.

Followers are the **business** asset (LIVE/Shop/owned audience), not the reach mechanism. (Full
model: `references/the-growth-engine.md`.)

## Step 0 — Read the foundation + the current state

Load `the brand profile`, `social-strategy.md`, `audience.md`. Get the **goal** and the **current
state** from native TikTok analytics (completion %, rewatch, shares, traffic source FYP vs Search vs
Profile, follows-per-video) — needs a business/creator account; WoopSocial has no analytics.

## Step 1 — Diagnose the broken stage/phase

Find where it's stuck in the **test-and-expand loop**: Phase-1 death (hook/completion) → Phase-2
plateau (cold-audience hold) → follow-conversion → search → volume/consistency → niche → community. A
growth problem is almost always **one** stage. See the diagnosis table in
`references/features-and-diagnosis.md`.

## Step 2 — Fix completion + rewatch (the dominant signal)

If reach is the issue: rebuild the **1-second hook**, raise **completion toward ~70%+** (fast pacing,
no dead air, right length), and add a **loop/rewatch trigger**. → `tiktok-script`, `hook-writer`. See
`references/completion-search-volume.md`.

## Step 3 — Build the search lane (evergreen discovery)

Put the **primary keyword in spoken audio + on-screen text + caption** (the triple mention), write
captions like search queries, and build keyword clusters so videos get found for months independent
of the FYP. → `hashtag-strategy`/`social-seo`, `tiktok-script`.

## Step 4 — Run consistent at-bats + read patterns

A sustainable cadence (commonly ~3–5×/week, quality-gated) gives the algorithm more tests; **judge by
patterns across many videos, not one flop**; the back-catalog resurfaces. **Photo Mode carousels** are
cheap extra at-bats where the niche fits (high-ceiling, niche-dependent — not a reach hack) →
`tiktok-photo-mode`. → `content-calendar`, `viral-reverse-engineering`. See
`references/completion-search-volume.md`.

## Step 5 — Convert + retain with native features

- **Convert:** if views are high but follows are low, it's the **profile** + no reason to follow →
  `profile-optimization` + a **Series/Parts** (drives binge + follows).
- **Reach features:** **Stitch/Duet** to piggyback momentum; **pinned comment** to seed engagement.
- **Community/business:** **LIVE** (needs ~1k followers), playlists, video replies — for warm fans,
  not early reach. See `references/features-and-diagnosis.md`.

## Step 6 — Niche, cadence, measurement

- **Tighten the niche** so the interest graph can categorize and recommend you ("sides of TikTok").
- **Sustainable cadence** → `content-calendar`.
- **Measure** via native analytics (completion, rewatch, shares, traffic source, follows-per-video).
  No WoopSocial analytics; **follower count isn't the goal metric.**

## Orchestration map

tiktok-growth diagnoses and routes; these execute: `tiktok-script` · `tiktok-photo-mode` ·
`hook-writer` · `caption-writer` · `profile-optimization` · `content-calendar` · `hashtag-strategy` ·
`trend-jacking` · `viral-reverse-engineering` · `cross-platform-repurposing` · `scheduling-and-queue`.

## Quality bar — self-check

- Did I **diagnose the broken stage/phase** rather than spray generic tips?
- Did I center **completion (~70%+) + rewatch** as the signals, and the **1-second hook**?
- Did I build the **search lane** and frame growth as **consistent at-bats + patterns**?
- Did I treat **followers as a business asset**, not a reach lever?
- Did I route to the right skills, with **sustainable cadence** and **native-analytics** measurement?
- **No bought followers / no #fyp / no polished-ad advice / no guarantees**, and the **flux** caveat?

## Edge cases & pushback

- **"Buy followers / I need followers for reach"** → refuse fake engagement; follower count isn't a
  ranking factor; reframe to completion/search + followers-as-business-asset.
- **"~200 views then dead"** → Phase-1 death → hook + completion → `tiktok-script`/`hook-writer`.
- **"One flop, the algorithm hates me"** → single videos are noise; consistent at-bats + read
  patterns.
- **"Guarantee me viral"** → no guarantees; stack the odds; note the 2026 algorithm flux.
- **Scattered niche** → tighten the lane so the interest graph can categorize you.
- **"Use LIVE to grow"** (small account) → LIVE needs ~1k and is community/monetization, not early
  reach.
- **"Which video performs best?"** → native TikTok analytics; no WoopSocial analytics.

## Related skills

- `brand-profile`, `social-strategy`, `audience-research` — the positioning growth rests on.
- `tiktok-script`, `hook-writer`, `caption-writer` — the content that earns completion + search.
- `profile-optimization` — converts reach to follows; `content-calendar` — sustainable at-bats.
- `hashtag-strategy`/`social-seo` — the search/keyword layer; `trend-jacking` — sounds/trends.
- `viral-reverse-engineering` — read patterns across videos; `tiktok-video-publishing` /
  `tiktok-photo-mode` + `scheduling-and-queue` — publish.

## References

- `references/the-growth-engine.md` — interest graph, the 3-phase test, the signals, the loop, flux.
- `references/completion-search-volume.md` — the three pillars: completion/rewatch, search/SEO, volume + patterns.
- `references/features-and-diagnosis.md` — native features, niche, followers-as-business, symptom→stage→fix.
- `references/examples.md` — worked diagnoses with routing, plus honest expectations.

### Reference: completion search volume

# Completion, Search & Volume — the three TikTok pillars

The three growth levers that are *distinctively* TikTok (more so than on Instagram). Pull these and
the FYP works in your favor.

> Re-verify benchmarks quarterly (algorithm in flux through ~mid-2026); the principles are durable.

## Pillar 1 — Completion + rewatch (the dominant signal)

TikTok rewards one thing above all: **content people watch to the end, then watch again.**

- **Aim ~70%+ completion** to have a real shot at going wide. That bar rose from ~50% in 2024, which
  means **hooks and pacing have to be stronger than they used to be.**
- **The first ~1 second** decides Phase 1. No intro, no logo, no slow build — open on the claim, the
  stakes, or a striking visual. (→ `hook-writer`, `tiktok-script`.)
- **Design for rewatch/loop** — the single most under-used lever. A seamless loop (the end flows into
  the start), a fast line worth catching, a hidden detail, or density that needs two watches. A
  rewatch counts the whole video again — it's the highest-leverage second you'll spend.
- **Match length to completion, not to a number.** A 30-second video at 80% beats a 3-minute one at
  40%. Shorter is usually safer for completion; go long only when the payoff sustains it.

If completion is low, nothing else matters — fix this first.

## Pillar 2 — Search / SEO (the evergreen pillar, bigger than on IG)

TikTok is a **search engine**, especially for younger users, and search is a *larger* growth channel
here than on Instagram. Most TikTok searches happen during exploration (people browsing for ideas),
so search-optimized content gets discovered for **months**, independent of the FYP lottery.

- **The triple mention:** put your **primary keyword in the spoken audio, the on-screen text, and the
  caption** (front). TikTok transcribes audio and reads on-screen text — saying it + showing it +
  writing it is the core ranking move. (→ `tiktok-script`, `hashtag-strategy`/`social-seo`.)
- **Write captions like search queries** — the phrases people actually type ("how to schedule posts
  for free"), not clever copy.
- **Build keyword clusters** — multiple videos around a topic make TikTok see you as the answer for
  that query. TikTok content also ranks on **Google**, a bonus discovery lane.
- Hashtags are supporting keyword signals (treat as keywords, niche over `#fyp`) — not the main lever.

Search turns each video into a long-lived asset, not a 48-hour flash. This is how you grow *between*
viral hits.

## Pillar 3 — Volume of at-bats + read the patterns

Because every video is an independent, cheap **test**, growth is a numbers-and-learning game:

- **Consistent at-bats.** A sustainable cadence (commonly ~**3–5×/week**, more if you can keep
  quality) gives the algorithm more tests to find your winners and learns your style. Consistency
  beats sporadic viral attempts; once-a-week-or-less reduces priority. **Match cadence to capacity**
  (→ `content-calendar`) — quality-gated, because low-effort posts get buried.
- **Judge by patterns, not single videos.** One flop is noise. Look across many videos: which
  *hooks*, *topics*, or *formats* repeatedly land? That pattern is your signal — do more of it.
  (→ `viral-reverse-engineering` to extract the mechanism.)
- **The back-catalog keeps working** — videos can resurface weeks later, and search keeps old videos
  discoverable. Every good post is a durable asset, so volume compounds.

The mindset: **produce → test → read the pattern → double down → prune.** Not "make one perfect video
and hope."

### Reference: examples

# Examples — growth diagnoses

Worked TikTok diagnoses showing the test-and-expand loop, the broken-phase call, and the routing —
plus honest expectations. Subject: a solo founder building a SaaS social scheduler. Voice context is
the blunt indie-founder voice; your output uses the loaded `the voice guide`, `social-strategy.md`,
`audience.md`.

---

## Diagnosis 1 — "200 views then it stops"

**Signals (native analytics):** videos stall at ~200 views; average watch time low; slow intros;
completion well under 70%.
**Broken stage:** **Phase-1 death.** The video isn't holding the test audience, so it never expands.
**Prescription:**
- Rebuild the **1-second hook** (open on the claim/stakes; no "hey guys"). → `hook-writer`,
  `tiktok-script`.
- Raise **completion** — faster pacing, cut dead air, shorter cut, add a **loop/rewatch trigger**.
- This is a completion problem, not a followers or volume problem.
→ Re-check average watch time / completion % in analytics.

## Diagnosis 2 — "Good views, barely any followers"

**Signals:** some videos hit 20–50k; follower count crawls; profile is a vague bio; every video is a
one-off with no through-line.
**Broken stage:** **Follow-conversion.** Cold viewers watch and leave — no reason to follow.
**Prescription:**
- Fix the **profile** (3-second test, searchable name, who/what/why, pinned). → `profile-optimization`.
- Give people a reason to follow: a **Series** ("Building [Product] — Part N") so viewers come back
  for the next episode, and a **consistent niche** so a follow means "more of this."
→ Track **follows-per-video** and profile visits.

## Diagnosis 3 — "I rely on the FYP lottery and it's inconsistent"

**Signals:** reach swings wildly; nothing discoverable between hits; no keywords in captions/audio.
**Broken stage:** **Search** (missing the evergreen lane) + **volume/consistency.**
**Prescription:**
- Build the **search lane**: triple-mention keywords (spoken + on-screen + caption), captions as
  search queries, keyword clusters. → `hashtag-strategy`/`social-seo`, `tiktok-script`.
- Sustainable **at-bats** (~3–5×/week, quality-gated) → `content-calendar`; **read patterns** across
  videos to find repeatable winners → `viral-reverse-engineering`.
→ Watch the **traffic-source** split (FYP vs Search vs Profile) climb on Search.

---

## Honest expectations (say this)

- **The interest graph is meritocratic but ruthless** — it rewards what the video *does to viewers*,
  not your follower count or effort. Good news for small accounts; humbling for everyone.
- **Followers don't buy reach.** Reach is per-video (completion, rewatch, search). Followers are the
  business asset (LIVE/Shop/owned audience).
- **One flop is noise.** Judge by patterns across many at-bats; the back-catalog can resurface weeks
  later.
- **No hacks, no bought followers, no guarantees** — virality has luck; you stack the odds.
- **Flux:** the US algorithm is retraining through ~mid-2026 — expect swings; hold to fundamentals.
- **No WoopSocial analytics** — read native TikTok analytics (needs a business/creator account).

---

## What the diagnoses share

- They name **one broken stage/phase** of the loop, not a tip list.
- They **route to the specific skill** that fixes it.
- They center **completion/rewatch**, the **search** lane, and **consistent at-bats**.
- They treat **followers as a business outcome**, set **honest expectations**, and use **vanity-free
  metrics**.

### Reference: features and diagnosis

# Features & Diagnosis

The TikTok-native growth features, and the diagnostic that routes a stuck account to the skill that
fixes it. tiktok-growth diagnoses and orchestrates; it doesn't re-do the content.

## Native growth features (use the right one for your stage)

- **Stitch** — clip the start of another video and add your take. Embeds you in an existing
  conversation; contextual relevance retains viewers and lifts watch time. Great for reactions/hot
  takes in your niche.
- **Duet** — pair your video beside a trending/high-visibility one; piggybacks its momentum and
  exposes you to that creator's audience across FYPs.
- **Series / Parts (Part 1 / 2 / 3)** — TikTok recommends episode 2 to viewers of episode 1, driving
  **session depth and follows**. One of the strongest follow-conversion tactics — give people a
  reason to come back.
- **Pinned comment** — within the first hour, pin a comment that seeds conversation or points to
  "Part 2" / a resource. Drives comment engagement and watch time.
- **Video replies to comments** — answer a good comment with a new video; feeds the comment culture
  and gives you free content ideas that already have demand.
- **Playlists** — group videos by topic for **bingeing and search** (back-catalog discovery).
- **LIVE** — algorithmic promotion for active creators + monetization (gifts, subscriptions, live
  shopping). **Requires ~1,000 followers.** A *community/business* tool for warm fans — **not** an
  early-growth reach lever.

Match the feature to the stage: Stitch/Duet/Series help **reach + follows** early; LIVE/playlists
deepen an **existing** audience.

## Niche clarity — train the interest graph

TikTok clusters content and viewers by interest ("sides of TikTok" — TechTok, BookTok, etc.). A
**tight, consistent niche** trains the algorithm on who to show you to; a scattered account (gaming +
cooking + marketing) confuses the interest graph and stalls. Define the lane, reinforce it with
keywords (caption/on-screen/audio), and use niche community hashtags to signal which "side" you're
on.

## Followers are a business asset, not a reach mechanism

Because follower count isn't a ranking factor, the goal of growth isn't "followers for reach." It's:

- **Reach** comes from content performance (completion, rewatch, search) — per video.
- **Followers** are your **owned audience** — they unlock **LIVE** (≥1k), **Shop/affiliate**,
  repeat-binge of your back-catalog, and a warm base that improves early signals. They're a business
  outcome, not the reach input.

So measure reach/views/completion for distribution, and followers/profile-visits/leads for the
business — don't chase follower count as if it drives reach.

## The diagnosis — symptom → broken stage → fix

| Symptom | Broken stage | Primary fix (skill) |
|---|---|---|
| ~200 views then stops | **Phase-1 death** — weak 1-sec hook / low completion | `tiktok-script`, `hook-writer` (hook + completion + loop) |
| Decent early views, plateaus fast | **Phase-2** — doesn't hold a colder/broader audience | broaden the hook, add a rewatch trigger, less inside-baseball |
| Views but **few follows** | **Follow-conversion** — no reason to follow / weak profile | `profile-optimization` + **Series** + consistent niche |
| Not found in search | **Search** — weak keywords | `hashtag-strategy`/`social-seo` + `tiktok-script` keyword layer |
| One hit, then nothing | **Volume/consistency** — no repeatable system | `content-calendar` + read patterns (`viral-reverse-engineering`) |
| Scattered, can't get traction | **Niche** — interest graph can't categorize you | tighten the niche/lane |
| Followers don't engage / no community | **Retention/community** — no relationship | comments, video replies, Series, LIVE (if ≥1k) |
| Views dropped suddenly in 2026 | **Flux/quality** — algorithm retraining + low-effort detection | fundamentals, original native quality |

Most "TikTok won't grow" problems are **one** of these — find which, fix that.

## What doesn't work (skip)

- **Buying followers / engagement / pods** — fake signals hurt performance and risk the account; and
  followers don't even drive reach.
- **`#fyp` / generic mega-tags** — no FYP boost; niche/keyword tags only (see `hashtag-strategy`).
- **Polished, ad-style videos** — underperform vs native; "make TikToks, not ads."
- **Low-effort volume** — detected and buried; at-bats must be quality-gated.
- **Quitting after one flop** — single videos are noise; read patterns across many.

### Reference: the growth engine

# The Growth Engine

How TikTok growth actually works in 2026 — the model the rest of this skill builds on. It's
meaningfully different from Instagram, so don't carry over IG assumptions.

> The US algorithm is being retrained on US user data through ~mid-2026 (ownership transition), so
> expect distribution fluctuations — focus on fundamentals (watch time, completion, shares), which
> carry over regardless. Re-verify specifics quarterly.

## TikTok is an interest graph, not a social graph

The defining fact: **follower count is not a ranking factor.** TikTok evaluates **every video
independently** and tests it on a cold audience. A zero-follower account can hit millions; a big
account can flop. **~70–80% of the For You feed is content from accounts the viewer doesn't follow.**

The consequence: **you don't grow by accumulating followers for reach** (TikTok gives reach to
non-followers freely). You grow by **winning the FYP test repeatedly** with content people watch to
the end, and by **owning search**. Followers are the *business* asset (LIVE, Shop, owned audience),
not the reach mechanism (see `features-and-diagnosis.md`).

## The test-and-expand model (the "at-bats" engine)

Every video runs a lottery in phases:

- **Phase 1 — the test (~100–500 viewers, first 30–90 min).** A mix of your followers and
  interest-matched non-followers. **Watch-time/completion %** is the key metric here. Most videos
  live or die in this window — which is why the **first ~1 second** matters more than anything.
- **Phase 2 — expansion (~1K–50K, progressively less targeted).** Can it hold a broader, colder
  audience that has no context for you? Most "good" videos plateau here.
- **Phase 3 — breakout (100K+).** Only a small share reach this.

Two implications: (1) each post is a **cheap at-bat** — more quality at-bats = more chances to hit;
(2) **videos can resurface days or weeks later** if engagement picks up, so the back-catalog keeps
working (TikTok isn't chronological). Note: a warm, **engaged following helps early signals** in the
Phase-1 window, so retention still matters — but follower *count* itself isn't the lever.

## The signals (2026), strongest first

1. **Completion rate** — #1. The bar has risen: aim for **~70%+ completion** to have a real shot at
   going wide (up from ~50% in 2024). Shorter, tight videos with high completion beat longer ones
   that lose people.
2. **Rewatch / loop rate** — now outranks follower count; one of the strongest distribution signals.
   Design a loop or a second-watch reward.
3. **Shares + saves + meaningful comments** — strong "this triggered action" signals. Comment
   *quality* beats count.
4. **Follows-from-video, profile visits** — sustained-interest signals.
5. **Likes** — the **weakest** signal. Don't optimize for likes.

Metadata (captions, keywords, hashtags) mostly helps **search** and clustering, not the initial FYP
test (see the search pillar in `completion-search-volume.md`).

## The growth loop

Every growth problem is a **specific broken stage or phase** in this loop — diagnose it before
prescribing (see `features-and-diagnosis.md`). Don't apply random tips.

## Native, not polished

TikTok rewards **TikTok-first, authentic** content over polished ads (audiences prefer a
less-polished aesthetic; "make TikToks, not ads" — see `tiktok-script`). Low-effort content gets
detected and buried, so "volume" means **consistent quality at-bats**, not spam.


## 2026 source-pack update

<!-- source-pack:tiktok-script -->
### From `tiktok-script` (Social Media Skills 1.0.1, MIT, Frank Heijdenrijk)

# TikTok Script

TikTok is the purest **discovery engine** in social: the For You Page decides reach from how people
respond to the video, not from your follower count — so every TikTok has to earn its reach from
scratch. That makes the rules specific, and different from Reels:

1. **The hook is brutal — ~1 second.** Stop the scroll instantly on three channels (verbal +
   on-screen text + visual) or the video is invisible.
2. **Watch-time and rewatches are everything.** Design for completion and a loop, not just a hook.
3. **Make TikToks, not ads.** Native, authentic, slightly-raw content beats polished/ad-like
   content. This is the biggest brand mistake on TikTok — and the pushback this skill makes.
4. **Sound and trends are part of discovery** — ride them where they fit, never forced.
5. **TikTok is also a search engine** — keywords (spoken + on-screen + caption) get you found.

(Full mechanics in `references/tiktok-mechanics.md`.)

## Step 0 — Read the foundation first

Load `the brand profile` and `the voice guide`. Voice carries into the spoken script and the caption. Carry
guardrails and compliance rules.

## Step 1 — Lock the concept, goal, and format

- **One idea** — a TikTok does one thing.
- **Goal** — reach, saves, follows, or comments (shapes the close/CTA).
- **Format** — talking head, storytime, POV, tutorial, listicle, green-screen, Stitch/Duet, or
  faceless voiceover. Match it to the message *and* who's making it. See `references/formats-and-sound.md`.

## Step 2 — Decide the sound

Ride a **trending sound** only where it genuinely fits; otherwise use **original audio** (most
brand/founder content) or a commercial-safe music bed. A forced trend hurts. For live trend research
and timing, hand off to `trend-jacking`. See `references/formats-and-sound.md`.

## Step 3 — Write the 1-second hook

Use `hook-writer`. Fire the hook on all three channels at once in the first ~1–3 seconds — no intro,
no logo, no "hey guys." It must be true (no clickbait the video won't pay off). See
`references/hooks-and-retention.md`.

## Step 4 — Structure for watch-time and the loop

Front-load value, keep an open loop, cut all dead air, and design a **loop or rewatch trigger** so
the ending feeds the start (rewatches are one of the strongest FYP signals). Re-hook mid-video for
longer scripts. See `references/hooks-and-retention.md`.

## Step 5 — Write the production doc

Output a shootable doc — a row per beat with **shot · on-screen text · spoken · sound · timing** —
so it can be filmed or generated as-is, not a vague paragraph.

## Step 6 — TikTok SEO + caption + hashtags

Place target **keywords in the spoken script, on-screen text, and caption** (TikTok reads all
three). Use keyword + niche hashtags, not generic high-volume ones. Hand the caption to
`caption-writer`.

## Step 7 — Production: film-first, or the Veo pack

Default to **native filming** for faces/voices (it out-trusts AI on TikTok). For **faceless niches,
b-roll, or unfilmable concepts**, use the bundled Veo prompt pack
(`references/veo-prompt-pack.md`; API layer in `tools/integrations/veo.md`) — generated
"native/handheld," not glossy. **AI-disclosure** is auto on TikTok via WoopSocial.

## Step 8 — Hand off

- **Caption →** `caption-writer`.
- **Schedule →** `scheduling-and-queue` (upload the video to WoopSocial Media, then schedule).

## Quality bar — self-check

- Does the **hook land in ~1 second** on all three channels, with no intro tax?
- Is it built for **watch-time** (fast, no dead air) with a **loop/rewatch trigger**?
- Is the **sound** chosen intentionally and does it actually fit?
- Is it **native, not ad-like**?
- Are **TikTok-search keywords** in spoken + on-screen + caption?
- Is the output a **shootable production doc**?
- On-voice; truthful hook; AI-disclosure where generated?

## Edge cases & pushback

- **"Make it a polished ad with our tagline"** → push back: ad-style underperforms on TikTok;
  deliver a native version that still hits the goal.
- **"Put the trending dance sound on our B2B explainer"** → don't force a mismatched trend; pick a
  sound/format that fits, or original audio.
- **"Generate it with AI instead of filming"** → fine for faceless/b-roll, but flag that filming
  often wins on TikTok; recommend honestly.
- **Thin concept** → shape the one idea; don't pad to fill time.
- **Repurposing a Reel** → re-fit for TikTok (native tone, sound, search keywords), don't cross-post
  the watermarked identical file — see `cross-platform-repurposing`.
- **Regulated/sensitive** → carry guardrails; only verifiable claims; required disclaimers.

## Related skills

- `brand-profile`, `voice-builder` — voice + guardrails.
- `short-form-video-script` — the master scripting craft this specializes for TikTok.
- `hook-writer` — the 1-second hook.
- `trend-jacking` — live trend/sound research and timing.
- `reels-script` — Instagram Reels; `youtube-shorts` — Shorts; `cross-platform-repurposing`
  — adapt across them.
- `caption-writer` — the caption; `scheduling-and-queue` — schedule the post.
- `tools/integrations/veo.md` — the Veo API/connection layer.

## References

- `references/tiktok-mechanics.md` — the FYP discovery engine, signals, native rule, TikTok SEO, length.
- `references/hooks-and-retention.md` — the 1-second hook, watch-time tactics, loop/rewatch design.
- `references/formats-and-sound.md` — TikTok formats + sound/trend strategy and the fit test.
- `references/veo-prompt-pack.md` — AI-video pack for faceless/b-roll, with the native-beats-AI caveat.
- `references/examples.md` — worked production docs, with loops + SEO, vs a polished-ad version.

### Reference: examples

# Examples — TikTok scripts

Worked scripts as production docs (shot · on-screen text · spoken · sound · timing), with a
1-second hook, a loop, and TikTok-search keywords — plus a "polished ad" version for contrast. Voice
is the blunt indie-founder voice from earlier skills (short, dry, no exclamation marks, concrete).
Your output uses the loaded `the voice guide`.

---

## Example 1 — Storytime / talking head (filmed) · ~30s · goal: reach + saves

**Concept:** we deleted our most-requested feature; the boring button won.
**Sound:** original audio (your voice). **Format:** talking head, handheld.

| Time | Shot | On-screen text | Spoken |
|---|---|---|---|
| 0:00–0:02 | Close, mid-sentence, looking at camera | **"We deleted our #1 requested feature."** | "We spent six months on the feature everyone asked for. Then we deleted it." |
| 0:02–0:10 | Same, quick cut | "nobody used it" | "Every sales call, people begged for it. We shipped it. Nobody touched it." |
| 0:10–0:20 | Slight push-in | "the boring button won" | "What they actually used was a tiny export button we kept ignoring. Built it in two days. Most-used thing we have." |
| 0:20–0:28 | Cut, direct | "watch what they DO" | "People tell you what sounds good and do something else. So now we watch behavior, not surveys." |
| 0:28–0:30 | Back to opener framing | "so we deleted it." | "Which is how we ended up deleting our most-requested feature." ← loops to 0:00 |

**Loop:** the last line flows back into the first frame — it replays seamlessly.
**TikTok SEO:** "feature", "SaaS product", "build" spoken + on-screen; caption: "How we decide what
to build for our SaaS — behavior over requests." Keyword + niche hashtags (#buildinpublic #saas
#productmanagement), not generic ones.
**Caption + hashtags → `caption-writer`. Schedule → `scheduling-and-queue`.**

---

## Example 2 — Faceless listicle (AI b-roll + voiceover) · ~20s · goal: reach + saves

**Concept:** 3 tools that replaced a $200/mo stack. **Format:** faceless, voiceover over b-roll.
**Sound:** trending upbeat sound, cuts synced to the beat.

| Time | Shot (Veo b-roll) | On-screen text | Voiceover |
|---|---|---|---|
| 0:00–0:02 | Fast push-in on a cluttered dashboard | **"3 tools that killed my $200/mo stack"** | "Three tools that replaced two hundred dollars a month." |
| 0:02–0:08 | Tool 1 in use | "1. ___ (free)" | "One — handles all my scheduling. Free tier covers it." |
| 0:08–0:13 | Tool 2 | "2. ___" | "Two — does what I paid fifty bucks for." |
| 0:13–0:18 | Tool 3 | "3. ___ (the sleeper)" | "Three — the one nobody talks about. Wait for this one." ← open loop paid off |
| 0:18–0:20 | Back to first frame | "save this 👇" | "Save it before you renew anything." |

**Loop:** "save this" + the fast pace invites a rewatch to catch all three.
**Veo note:** b-roll only; per `veo-prompt-pack.md`, this is a fair AI use (faceless, cutaways) —
but a founder review to camera might out-trust it. **AI-disclosure auto on TikTok.**

---

## Contrast — the "polished ad" version (do NOT do this)

- 0:00 a 2-second animated logo sting.
- A voiceover in brand-announcer tone: "At [Company], we believe…".
- Glossy, color-graded, no face, tagline card at the end.

→ Reads as an ad in the first second; scrolled. On TikTok, the handheld founder-to-camera version
beats it every time. If a user asks for the ad version, redirect to native.

---

## What the good examples share

- A **1-second hook** on all three channels (verbal + on-screen text + visual).
- **Fast pace, no intro tax, no dead air.**
- A **loop / rewatch trigger** built into the ending.
- A **sound choice** named (original vs trending) and, when relevant, beat-synced.
- **TikTok-search keywords** in spoken + on-screen + caption.
- Native, not ad-like; on-voice; AI-disclosure where generated.

### Reference: formats and sound

# Formats & Sound

Pick the format that fits the idea and the creator's comfort, then decide the sound. Both are
TikTok-specific choices that a generic "video script" misses.

## TikTok formats

- **Talking head** — you, to camera, with energy. The TikTok default; rewards personality. Best for
  opinions, tips, storytime, hot takes.
- **Storytime** — a narrative with tension and a payoff ("we deleted our most-requested feature.
  here's what happened"). High completion when the hook promises a real resolution.
- **POV / skit** — "POV: you're the founder who…". Relatable, native, shareable.
- **Tutorial / how-to** — screen-record or demo; strong for saves and search. Number the steps.
- **Listicle** — "3 tools that…". Fast, dense, rewatchable; great loop fuel.
- **Green-screen explainer** — talk over an article/screenshot/chart. Easy, native, credible.
- **Stitch / Duet reaction** — react to or extend another video; piggybacks reach + adds your POV.
- **Faceless / voiceover** — b-roll or AI visuals + voiceover, no on-camera presence. For niches,
  shy creators, or scaled output (this is where the Veo pack earns its place — see
  `veo-prompt-pack.md`).

Match format to the message and to who's making it: don't script a dance skit for someone who won't
perform it, or a faceless voiceover when a founder's face would build more trust.

## Sound strategy

Sound is part of TikTok discovery, not decoration. Three choices:

1. **Ride a trending sound** — a rising sound can give early algorithmic lift and signals "native."
   Use when it **genuinely fits** the mood or format. Catching a sound early (on the way up) beats a
   played-out one.
2. **Original audio** — your own talking/voiceover. Best for storytime, tutorials, opinions — and a
   great original audio can itself spread (others use it). Most brand/founder content lives here.
3. **Music bed** — licensed/commercial-safe track for vibe under a voiceover. Mind **commercial
   sound licensing** for brand accounts (the trending-but-unlicensed song can be a rights problem;
   use TikTok's commercial library or original audio).

### The fit test — don't force a trend

A trend or sound must serve the message and suit the audience. Forcing the current dance sound onto
a B2B compliance explainer reads as try-hard and hurts trust. If a trend doesn't fit: use original
audio, or find a format-level trend (a structure, a meme template) that does. For live trend
research and timing, hand off to **`trend-jacking`** — this skill rides a sound where it fits; it
doesn't chase the trend feed.

## The sound *as* the hook

Sometimes the sound is the hook — a recognizable audio drop, a beat switch synced to your cut, a
sound everyone associates with a format. When you use a trending sound, sync your hook frame and
cuts to its beats; the familiarity does some of the scroll-stopping for you.

## Output note

In the production doc, name the **sound choice** (trending / original / music) and, when it matters,
the **beat sync** (which cut lands on which beat). That's the TikTok-native detail a generic script
leaves out.

### Reference: hooks and retention

# Hooks & Retention on TikTok

Watch time, completion, and rewatches are the FYP's top signals — so the hook and the retention
design are where a TikTok is won or lost. This is the craft layer.

## The first second

You have ~1 second to stop the scroll, and ~3 to convince them to stay. Fire on three channels at
once:

- **Verbal hook** — the first words out of your mouth (or the voiceover's). No preamble.
- **On-screen text hook** — a bold text line that states the stakes/curiosity (also caught by
  sound-off viewers).
- **Visual hook** — motion, a striking first frame, a pattern interrupt (do something unexpected in
  frame).

Pull the hook mechanism from `hook-writer`. Banned openings: "Hey guys," a logo/intro card, a slow
pan, "In this video I'm going to…". Start *in* the action or the claim.

## Hook angles that work on TikTok

- **The bold claim / contrarian** — "Your most-requested feature is the one to delete."
- **The open loop** — "I lost $40k learning this. Here's the 20-second version."
- **The result / number** — "We went from 0 to 10k users with one boring button."
- **The callout** — "If you run a SaaS, stop doing this."
- **The POV / relatable** — "POV: the feature everyone begged for, that nobody used."
- **The "wait for it"** — promise a payoff that requires watching to the end (loop fuel).

Whatever the angle, it must be **true** — no clickbait the video doesn't pay off. A betrayed hook
tanks watch time on the *next* video too (TikTok learns).

## Retention design — keep them to the end

- **No intro tax.** The value starts at second 0. Cut anything before the hook.
- **Fast pace.** Tight cuts, no dead air, no rambling. Trim every pause.
- **Open loops.** Pose the question early, answer it late ("the third one surprised me").
- **Re-hook mid-video.** A second curiosity bump around the middle for longer videos.
- **Front-load value, but hold one payoff** for the end to pull completion.
- **Captions/on-screen text** keep sound-off viewers in.

## Design for the rewatch / loop

Rewatches are one of the most powerful signals, and the most underused lever:

- **Seamless loop** — end the video so the last frame/line flows back into the first, so it replays
  without a seam. The viewer watches twice before realizing.
- **The rewatch trigger** — a detail, a fast line, or a "did you catch…" that rewards (and invites)
  a second watch.
- **Density** — pack enough that one watch isn't enough to absorb it (great for listicles/tips).

## Retention killers (cut these)

- A slow or branded intro.
- Burying the point ("so basically, what happened was, um…").
- Dead air / long pauses / filler.
- A hook the video doesn't deliver.
- Reading a script stiffly — TikTok rewards energy and a real person.

## The measurable check

A good TikTok script can answer: what's the **1-second hook** (all three channels)? where's the
**open loop**? what's the **loop/rewatch trigger**? is there **any** dead air? If the hook is weak
or the loop is missing, fix those before anything else.

### Reference: tiktok mechanics

# TikTok Mechanics — the discovery engine

TikTok is the most discovery-driven platform there is. Understanding *how* the For You Page (FYP)
decides what to push is the whole game — and it's different enough from Reels that a Reel reposted
to TikTok usually underperforms.

> Specs, lengths, and features change fast — re-verify quarterly. The principles are durable.

## Content-first, not follower-first

The FYP shows content based on **how people respond to it**, not on how many followers you have. A
zero-follower account can hit a million views; a big account can flop. TikTok tests every video on a
small audience, watches the signals, and expands reach if they're strong. This is why TikTok is the
best platform for reach from a standing start — and why **the video itself has to earn it every
time**.

## The signals that expand reach

In rough order of weight:

1. **Watch time / completion rate** — did people watch to the end? The single biggest signal.
2. **Rewatches / loops** — did they watch again? Hugely powerful; design for it.
3. **Shares** — sent to a friend / off-platform. The strongest "this is worth spreading" signal.
4. **Comments** — especially ones that spark replies.
5. **Saves**, follows, likes.

Everything in `hooks-and-retention.md` exists to maximize the first two.

## The brutal hook window

TikTok users scroll fast — you have **~1 second**, and the first ~3 seconds decide the video. If the
opening doesn't stop the scroll, nothing else matters. There is no warm-up, no "hey guys, welcome
back," no logo intro. The hook is verbal + on-screen text + visual, all at once. (See
`hooks-and-retention.md`.)

## Make TikToks, not ads

TikTok's own advice, and it's true: **native, authentic, slightly raw content outperforms polished,
ad-like content.** The platform's culture rewards a real person talking to a phone camera over a
glossy brand spot. Over-produced content reads as an ad and gets scrolled. This is the single most
common brand mistake on TikTok — and the core pushback this skill makes.

## Sound is central

TikTok is a sound-on platform built around audio. Trending sounds, original audio, and music are
woven into discovery — using a rising sound can give a video an early lift, and a great original
audio can itself become a trend. But a sound has to *fit* (see `formats-and-sound.md`); forcing an
irrelevant trend is worse than using none.

## TikTok is a search engine

Increasingly, people (especially younger users) **search on TikTok** like Google. Videos surface
for search queries and in "Others searched for" prompts. So TikTok SEO matters: say your **keywords
out loud**, put them in **on-screen text**, and in the **caption** — TikTok reads all three.
Keyword + niche hashtags beat generic high-volume tags.

## Length

- **Short (≈7–34s)** still dominates for FYP virality and rewatches — easiest to complete and loop.
- **Longer (1–3 min+)** works for storytime, tutorials, and search-driven content; TikTok supports
  ~10 min recorded in-app and up to ~60 min via upload (verify-quarterly). TikTok has nudged toward
  longer content, but short remains the safest bet for reach.
- **Let the idea pick the length** — never pad to fill time; dead air kills completion.

## Native features (use where they fit)

- **Stitch / Duet** — react to or build on another video (great for reach + commentary).
- **Green screen** — talk over an image/article (explainers, reactions).
- **CapCut** — the de-facto editor; trending templates, captions, transitions.
- **Auto-captions** — always on (accessibility + sound-off viewers); still add intentional on-screen
  text for the hook and keywords.

## Cadence & disclosure

- **Consistency over bursts** — regular posting feeds the algorithm more tests; treat timing as
  general guidance, not analytics (WoopSocial has no analytics surface yet).
- **AI-disclosure** — WoopSocial auto-discloses AI-generated media on TikTok; still follow TikTok's
  synthetic-media rules and the brand's policy.

### Reference: veo prompt pack

# Veo Prompt Pack — AI video for TikTok

When a TikTok is **faceless** (voiceover + visuals) or needs b-roll/establishing shots, this pack
maps the script's beats to AI-video prompts. It's the TikTok counterpart to the Veo pack in
`reels-script`. The **connection/API layer** (auth, model IDs, limits, disclosure) lives in
`tools/integrations/veo.md` — read it before generating.

> Tools and model versions move fast — re-verify quarterly against `tools/integrations/veo.md` and
> the official docs.

## Honest first: native filming usually beats AI on TikTok

TikTok rewards real, native, slightly-raw content (see `tiktok-mechanics.md` — "make TikToks, not
ads"). A founder talking to a phone camera typically **out-performs** a polished AI clip, because it
reads as authentic. So:

- **Default to filming** for talking-head, storytime, POV, reactions — anything with a face or a
  personal voice.
- **Use AI video for:** faceless niches, b-roll/cutaways, establishing shots, concepts you can't
  film (impossible scenes, product-in-context), or scaled faceless output where you've validated it
  works.
- Don't pitch AI as the better TikTok option when it isn't. Recommend it where it genuinely helps.

## Veo for TikTok — what fits

- **Vertical 9:16** native — correct TikTok frame.
- **~8-second clips** per generation → one prompt per beat; stitch/extend in CapCut.
- **Native audio** (Veo 3.1) — ambience/SFX; but TikTok voiceover/sound is usually added in edit.
- **Reference images + character consistency** — keep a subject/style stable across beats.

## The beat → prompt skeleton

For each script beat, write an 8-second prompt:

Note "native/handheld, not glossy" deliberately — default AI output skews over-polished, which is
exactly what underperforms on TikTok.

## Workflow

1. Generate per beat (each ~8s; expect ~60–180s/clip; retries are normal).
2. Assemble in CapCut: order beats, add the **voiceover**, **on-screen text/keywords**, captions,
   and the **sound** (trending/original — see `formats-and-sound.md`).
3. Keep the **1-second hook** on the strongest beat first.
4. Upload the finished MP4 to WoopSocial's **Media** domain (raw-bytes) and schedule via
   `scheduling-and-queue`.

## Compliance — AI-disclosure

All Veo output carries a **SynthID watermark** — it's AI-generated video. WoopSocial
**auto-discloses on TikTok**; follow TikTok's synthetic-media rules and the brand's policy (and EU
AI Act synthetic-media disclosure where relevant). Never fake testimonials or put fabricated claims
in generated video.

## Relationship to other pieces

- `tools/integrations/veo.md` = the API/connection layer (shared).
- `veo-3` mini-skill (Tier 2) = cinematic prompt craft.
- This pack = how `tiktok-script` applies Veo, with TikTok-native judgment.


## 2026 source-pack update

<!-- source-pack:tiktok-video-publishing -->
### From `tiktok-video-publishing` (Social Media Skills 1.0.1, MIT, Frank Heijdenrijk)

# tiktok-video-publishing

A **format-execution skill** — configure the TikTok VIDEO publish for reach + discovery + compliant
disclosure **and** write the search-optimized caption. The agent **configures the publish + writes the
caption**; the **video FILE is an input**; **WoopSocial publishes via `postType=VIDEO`** and auto-discloses
AI on TikTok.

## The POV: the publish config is the most controllable reach layer
The script gets filmed once, but the **publish config is set at upload and is the most controllable reach/
SEO layer.** Four levers: the **caption is search** (TikTok is a search engine; only the first ~100–150
chars show — lead with the primary keyword, not a teaser); **duet/stitch ON is free distribution** (others
remixing your video grows its engagement cluster); the **cover frame wins the profile grid + search**; and
**disclosure** (the `isBrandedContent`/`isYourBrand` flags) keeps you compliant. The **video file is an
input** — this skill makes it **land correctly and get found.**

## Read these first
1. **brand-profile** — voice/niche (and the search phrasing the audience uses).
2. **goals-and-kpis** — the goal (reach / saves / shop conversions).
3. the **script/video** (often from **tiktok-script**) — the topic to optimize the caption around.

## The framework: REACH
(Depth: `references/the-reach-framework.md`.)
- **R — Rank the caption:** lead-load the primary keyword (first ~100 chars) → value-prop → secondary
  keywords + niche hashtags; long-tail; mirror in on-screen text.
- **E — Engage-open settings:** `allowComment`/`allowDuet`/`allowStitch` **ON** for reach (restrict only
  for genuine brand-safety).
- **A — Attract with the cover:** a legible title-card `cover` image (the video's cover/thumbnail) that
  wins the profile grid + search.
- **C — Confirm disclosure:** `isBrandedContent`/`isYourBrand` **truthfully**, #ad up front; AI
  auto-disclosed on TikTok but **prohibited AI uses stay prohibited**; branded content can't be private.
- **H — Handle mode + specs + validate:** `privacyLevel` from platform-inputs; `DIRECT_POST` vs
  `MEDIA_UPLOAD` (trending sound); 1080×1920 9:16, ≤1GB, cap from `maxVideoPostDurationSec`; **validate**;
  no update → delete+recreate.

## The reality (verify-quarterly)
Caption-as-search (first ~100 chars, long-tail, Google surfacing, hashtag lift, pinned-comment = native);
duet/stitch/comments as reach levers; cover wins profile grid + search; privacy + disclosure (branded vs
your-brand, AI labels/prohibited uses, branded-can't-be-private); specs + length + DIRECT_POST vs
MEDIA_UPLOAD (trending sound): `references/video-publishing-2026-reality.md`. Caption-SEO formula,
reach-settings defaults, the full VIDEO publish-config block + worked examples:
`references/publish-config-and-recipes.md`.

## Honest scope (never violate)
- **The agent configures the publish + writes the caption.** The **video FILE is filmed by a human or made
  by the video skills** (`veo-3`/`luma`/`kling` + edited) — **WoopSocial doesn't film/edit/generate video.**
- **WoopSocial publishes via `postType=VIDEO`** (raw-bytes upload) and **auto-discloses AI on TikTok.**
  **No update** → edit = delete + recreate (only while `NOT_STARTED`).
- **Native/human:** **pinned comment + replies** (no comment surface) and **licensed trending sound** (use
  `MEDIA_UPLOAD`). **Disclosure truthful; prohibited AI uses stay prohibited; branded content can't be
  private.** **Never promise the FYP/virality; never fabricate metrics** (native analytics only). (Scope,
  distinctions + connections: `references/scope-and-connections.md`.)

## Distinct from its siblings (route correctly)
**tiktok-video-publishing (this)** = the VIDEO publish-config + search caption (duet/stitch/cover apply;
autoAddMusic ignored) · **tiktok-script** = writes the VIDEO SCRIPT (the content) · **tiktok-photo-mode** =
the PHOTO carousel (autoAddMusic applies; duet/stitch/cover don't) · **reels-script**/**youtube-shorts** =
other video formats · **caption-writer**/**hook-writer** = generic copy.

## Where this connects
Reads first: **brand-profile**, **goals-and-kpis**, the **script/video** (**tiktok-script**). Content
inputs (external to WoopSocial): **tiktok-script**, the **video** cluster (**veo-3**/**luma**/**kling**) +
editing, **image-prompt**/**ideogram**/**nano-banana** (cover frame), **hook-writer**/**caption-writer**.
Publish: **scheduling-and-queue → WoopSocial** (`postType=VIDEO`), **platform-specs-and-validation**
(validate + field rules), **content-calendar**. Engage/reuse/measure: **community-management** (pinned
comment + replies), **content-recycling** (→ Reels/Shorts), **analytics-and-reporting**, **experimentation-and-ab-testing**
(A/B caption/cover). Filming/editing, trending sound, and comments stay external/native.

## Definition of done
A search-optimized caption (primary keyword lead-loaded, value-prop, secondary keywords + niche hashtags,
mirrored in on-screen text); reach settings open (comment/duet/stitch ON unless brand-safety); a legible
title-card cover frame; truthful disclosure flags with #ad up front (and AI auto-disclosed, prohibited AI
uses excluded, branded never private); the full WoopSocial VIDEO config (postType VIDEO, privacyLevel from
platform-inputs, postMode chosen, specs right) validated before publish; the video file produced
externally, WoopSocial publishing postType VIDEO with AI auto-disclosure, edits via delete+recreate,
trending sound/pinned comment/replies left native, nothing fabricated and no promised FYP; correctly
distinguished from tiktok-script and tiktok-photo-mode.

### Reference: publish config and recipes

# Caption SEO, publish config + two worked examples

## Caption-SEO formula (first ~100 chars do the work)

Example: "Beginner home workout no equipment - 15 min, no jumping, no gym. #homeworkout #noequipment".
Lead with the search phrase (not "this saved me"); mirror it in **on-screen text** + the first spoken line.

## Reach-settings defaults (and the brand-safety tradeoff)
| Field | Default for reach | Restrict when |
|---|---|---|
| allowComment | ON (engagement engine) | active harassment / sensitive topic |
| allowDuet | ON (free distribution) | brand-safety / legal / sensitive |
| allowStitch | ON (free distribution) | brand-safety / legal / sensitive |
| privacyLevel | PUBLIC_TO_EVERYONE | testing (SELF_ONLY) — not for branded |

## WoopSocial VIDEO publish-config block (required fields)

Then **validate** (`POST /posts/validate`) — watch `TIKTOK_PRIVACY_LEVEL`, `TIKTOK_CONTENT_DISCLOSURE`,
`MEDIA`, `CONTENT`. **No update** → edit = delete + recreate (only while `NOT_STARTED`). Media specs +
raw-bytes upload: `tools/integrations/woopsocial.md`.

## DIRECT_POST vs MEDIA_UPLOAD
**DIRECT_POST** = publishes straight to TikTok (everything set via the API). **MEDIA_UPLOAD** = lands in
the creator's TikTok **inbox** to finish in-app — choose it when you want a **licensed trending sound** (the
API can't attach Commercial Music) or last-touch edits.

## Worked example 1 — educational, own brand (blunt indie-founder voice)

## Worked example 2 — paid partnership + trending sound (warm studio voice)

Both: keyword-led caption; reach settings open; title-card cover; truthful disclosure (#ad up front); specs
right; video file external; WoopSocial publishes postType VIDEO + auto-AI-disclose; metrics native (never fabricated).

### Reference: scope and connections

# Scope, distinctions + connections

tiktok-video-publishing is a **format-execution skill** — it configures the TikTok VIDEO publish for reach
+ discovery + compliant disclosure **and** writes the search-optimized caption. The agent **configures the
publish + writes the caption**; the **video FILE is an input**; **WoopSocial publishes via `postType=VIDEO`.**

## Honest scope (never violate)
- **The agent configures the publish** (SEO caption, cover direction, reach settings, disclosure, mode) —
  the **video FILE is filmed by a human or made by the video skills** (`veo-3`/`luma`/`kling` + edited in
  CapCut). **WoopSocial doesn't film/edit/generate video.**
- **WoopSocial publishes via `postType=VIDEO`** (raw-bytes upload, server MIME detection) and
  **auto-discloses AI on TikTok.** **No update** → edit = delete + recreate (only while `NOT_STARTED`).
- **Native/human steps:** **pinned comment + replies** (no comment surface) and **licensed trending sound**
  (use `MEDIA_UPLOAD` to hand off to the TikTok inbox).
- **Disclosure truthful** (`isBrandedContent`/`isYourBrand`); **prohibited AI uses stay prohibited** (fake
  endorsements, unlabeled deepfakes of real people) even though WoopSocial auto-discloses AI; **branded
  content can't be private.**
- **Never promise the FYP / virality; never fabricate metrics** — native analytics only. **Verify-quarterly**
  (`references/video-publishing-2026-reality.md`).

## Distinct from its siblings
- **tiktok-video-publishing (this)** — the **VIDEO publish-config + search caption** layer (duet/stitch/
  cover apply; autoAddMusic ignored).
- **tiktok-script** — writes the **VIDEO SCRIPT** (the content/hook/beats); this skill **publishes** it.
- **tiktok-photo-mode** — the **PHOTO carousel** (`autoAddMusic` applies; duet/stitch/cover do **not**).
- **reels-script** / **youtube-shorts** — other **video** formats.
- **caption-writer** / **hook-writer** — generic copy; this skill owns the **TikTok-SEO caption + full config.**

## Where this connects
- **Reads first:** `brand-profile` (voice/niche), `goals-and-kpis` (reach/saves/shop), and the **script/
  video** (often from `tiktok-script`).
- **Content inputs (external to WoopSocial):** `tiktok-script` (the script), the **video** cluster
  (`veo-3`/`luma`/`kling`) + editing, `image-prompt`/`ideogram`/`nano-banana` (the cover frame),
  `hook-writer`/`caption-writer` (copy lines).
- **Publish:** `scheduling-and-queue → WoopSocial` (`postType=VIDEO`), `platform-specs-and-validation`
  (validate + the field rules), `content-calendar` (cadence/peak windows).
- **Engage/reuse/measure:** `community-management` (pinned comment + replies), `content-recycling`
  (→ Reels/Shorts), `analytics-and-reporting` (watch-time/search readout), `experimentation-and-ab-testing` (A/B caption/
  cover). **Filming/editing, trending sound, and comments stay external/native.**

### Reference: the reach framework

# The REACH framework — configure a TikTok VIDEO publish for reach + discovery + safe disclosure

The publish config is the **most controllable reach/SEO layer** of a TikTok video — the caption is search,
duet/stitch are free distribution, the cover wins discovery, disclosure keeps you safe. REACH configures
the publish AND writes the search caption. **The video FILE is an input** (filmed by a human or made by the
video skills); **WoopSocial publishes via `postType=VIDEO`** and auto-discloses AI on TikTok.

## R — Rank the caption (caption = search)
- **Lead-load the primary keyword** in the first ~100 chars (the actual topic, not a teaser), then a
  value-prop line, then secondary keywords + **niche hashtags**. **Long-tail.** Mirror it in on-screen text.

## E — Engage-open settings
- Keep **`allowComment` / `allowDuet` / `allowStitch` ON** — duets/stitches are **free distribution**,
  comments are the **engagement engine.** Restrict only for genuine brand-safety (know the reach cost).

## A — Attract with the cover
- Set a **clickable cover frame** — a legible **title card** that wins the **profile grid + search.**
  WoopSocial sets the `cover` image as the video's **cover/thumbnail** (1080×1920, key text centred).

## C — Confirm disclosure (truthfully)
- **`isBrandedContent`** (third-party paid) / **`isYourBrand`** (own products) set **truthfully**; **#ad
  up front.** AI content → WoopSocial **auto-discloses on TikTok**, but **prohibited AI uses** (fake
  endorsements, unlabeled deepfakes of real people) **stay prohibited.** **Branded content can't be private.**

## H — Handle mode + specs + validate
- **`privacyLevel`** from platform-inputs; **`postMode`** `DIRECT_POST` vs **`MEDIA_UPLOAD`** (inbox →
  add a trending sound natively). **1080×1920 9:16, MP4/MOV ≤1GB**, length to goal, cap from
  `maxVideoPostDurationSec`. **Validate** before publish; **no update** → delete + recreate.

## The publish brief a request should fill

### Reference: video publishing 2026 reality

# TikTok video publishing 2026 — verified

*Volatile. Re-verify quarterly (specs, disclosure rules, account caps move).*

## The caption is search (the most controllable reach layer)
TikTok is a **search engine** (~40% of Gen Z search TikTok/IG over Google), and the caption (`content.text`)
is the **most controllable layer** — metadata is set at upload, unlike spoken content. **Only the first
~100–150 chars show** before "more," so:
- **Lead with the primary keyword phrase** — the actual topic, not a teaser/question.
- Then a **value-prop sentence** (what the viewer gets), then **secondary keywords + niche hashtags.**
- **Long-tail** beats broad ("home workout no equipment" not "workout"); use search-bar autocomplete.
- Caption max **4,000 chars**; mirror the keyword in **on-screen text** (TikTok OCR reads it) and the first
  spoken seconds. Well-optimized videos also surface in **Google**. A single relevant hashtag ≈ **+5%
  views / +9% interactions**; skip generic #fyp.
- **Pinned-comment** ("second caption" with extra keywords) is a known tactic — but WoopSocial has **no
  comment surface**, so it's a native/human step after publish.

## Duet / Stitch / comments = reach levers
**Leaving `allowDuet` / `allowStitch` ON is free distribution** — others remixing your video grows the
engagement cluster around it ("internal video linking"). **`allowComment` ON** feeds the engagement engine
(and keyword-rich replies add SEO). Only restrict for genuine **brand-safety**, and know the reach cost.
**These apply to VIDEO** (not PHOTO).

## Cover / thumbnail
The **cover frame** wins the **profile grid + search results** (the video's discovery "second life").
WoopSocial's **`cover`** field sets the video's **cover/thumbnail** — treat it as a **legible title
card** (1080×1920). Keep key text centred (UI overlays sit on the right/bottom).

## Privacy + disclosure
- **`privacyLevel`**: `PUBLIC_TO_EVERYONE` for reach; `SELF_ONLY` / `MUTUAL_FOLLOW_FRIENDS` /
  `FOLLOWER_OF_CREATOR` restrict. Discover allowed values via **platform-inputs** (`privacyLevelOptions`).
  **Branded content cannot be private** (verify).
- **Commercial disclosure** = TikTok's toggle: **Branded Content** (third-party paid → `isBrandedContent`)
  vs **Your Brand** (own products → `isYourBrand`). Set **truthfully**; put **#ad/#sponsored at the start.**
- **AI**: TikTok requires **visible labels** for AI-generated/altered people/voices/realistic scenes;
  **AI endorsements and unlabeled deepfakes of real people are prohibited.** WoopSocial **auto-discloses AI
  on TikTok**, but that doesn't make prohibited uses allowed.

## Specs + length + mode
- **1080×1920, 9:16**, MP4/MOV, **≤1GB** for auto-publish; below **540×960** gets upscaled/blurry. Default
  upload cap **3 min** (10 min for eligible accounts); read the per-account cap from **`maxVideoPostDurationSec`.**
- Length to goal: **11–18s** viral, **21–34s** storytelling, **30–60s** educational, **60–90s** search-
  optimized, up to 3 min deep dives. Strong hook in the **first 2s**; **~96% of reach** in the first 10 days.
- **`postMode`**: `DIRECT_POST` publishes directly; **`MEDIA_UPLOAD`** sends to the TikTok **inbox** so the
  creator finishes in-app — the way to **add a licensed trending sound** (the API can't attach Commercial
  Music; `autoAddMusic` is **PHOTO-only**). **No edit after scheduling** → delete + recreate.


## Changelog

- 1.0.0 (2026-07-21): Initial version.
- 1.1.0 (2026-10-24): Added missing operating rules from `tiktok-growth`.
