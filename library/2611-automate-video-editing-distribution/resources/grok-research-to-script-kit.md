# Grok Research-to-Script Kit

Turn what's happening on X right now into a fact-checked, shootable YouTube script — in one
Grok session. You film it. [Selects](https://tryselects.com) edits it from the script afterward.

```
[Grok, one session]                          [You]           [Selects]
find what's hot on X → verify → script  →   film it    →   script-based edit
```

Every rule in this kit exists because we watched Grok break it in testing. The example output
at the bottom is a real run, and every URL in it was independently verified.

---

## What Grok can and cannot see on X

Be clear about this before you build a video around it:

| | |
|---|---|
| Search all public posts in real time | ✅ yes — that is what `x_search` does |
| See engagement (views, likes, reposts) on results | ✅ yes — but it won't report them unless you force it (see URL RULES) |
| Read YOUR home feed / "your algorithm" | ❌ no — the recommendation feed exists only in your logged-in session |
| Log into your account | ❌ no |
| Analyze your own public posts | ✅ yes — via `from:yourhandle` searches |

So the workflow is **keyword-seeded**: you tell Grok what you care about, it scans that space.
If you don't know your seed, start with the optional Step 0 below — Grok reads your own public
posts and proposes candidates. It is a seed generator, not feed access.

## Prerequisites

Grok Build + the xsearch MCP server + an xAI API key with credit. Full setup:
https://raw.githubusercontent.com/CutbackVideo/automate-video-editing-distribution/main/resources/grok-setup-brief.md

The xsearch server ships two tools — make sure `grok mcp doctor` shows **2 tools discovered**
for xsearch. If it shows 1, re-download the server file (you have the old version):

- `x_search` — real-time X search (needs the API key)
- `x_post_stats` — free existence + engagement check for any X post URL (no key, no tokens)

You do NOT need the Selects MCP connection for this kit. Research and scriptwriting only.

---

## Step 0 (optional) — seed suggestion from your own posts

```
Run x_search about recent posts by @YOURHANDLE, passing the same handle in the tool's
"handles" parameter (this restricts results to that account — verified to work only when
the handle appears in BOTH the query text and the parameter). From my own posts, list the
3-5 topic areas I post about most, one line each. Then propose 3 seed keywords per area
for trend scanning. Do not invent posts; if the search returns little, say so.
```

## Prompt A — pinned topic (fill in your topic)

```
You are doing a research-to-script run in ONE session for a YouTube video. The topic is
PINNED: [TOPIC — e.g. "xAI's Grok Bot launch (announced Aug 11, 2026)"].

Steps, in order:
1. RESEARCH: run 3-4 x_search queries about the topic (last 4 days): launch details, what
   people are saying, standout reactions, real use cases people report.
2. SELECT URLS under URL RULES below.
3. VERIFY: separate what OFFICIAL sources state (the company's own pages/docs) from what is
   only community chatter. List: CONFIRMED facts (each with its official source URL) vs
   COMMUNITY claims (each with post URL, marked "community claim - verify before using").
4. SCRIPT: write a cold-open + "what launched" section, 150-175 words total (reads in about
   90 seconds), for a talking-head video, in the voice from the VOICE block.

URL RULES:
- Fill these roles: 1x PRIMARY (official announcement or original source post),
  1-2x REACTION (high-reach commentary), 1-2x HANDS-ON (someone who actually used it and
  reports specifics). Label each URL with its role and one line on why it was chosen.
- Max 1 URL per author across the whole set. Skip aggregator and engagement-bait accounts.
- Copy every URL VERBATIM from search results. Never reconstruct or "fix" a URL.
- A post must be about the topic itself. An impressive post about a different product
  ("adjacent") does not fill a slot, no matter its engagement.
- Then call x_post_stats on ALL selected URLs:
  * drop any that return ok:false — the URL is wrong or fabricated
  * drop REACTION/HANDS-ON posts with fewer than 20 likes (PRIMARY is exempt); search
    again for a replacement that passes
  * if nothing qualifying is found for a slot within budget, leave the slot EMPTY and
    write "no qualifying post found" — an empty slot is a valid result; a sub-gate post
    is not, and dropped posts may not reappear anywhere else in the report
  * report each post's likes/replies numbers next to its URL
- For view counts, report what x_search showed you or write "views: not shown".
  Never estimate an engagement number or describe it in words like "high visibility".

VERDICT RULES:
- CONFIRMED = stated on a domain or account owned by the subject company.
- COMMUNITY = everything else, however popular.
- "Independent authors" = distinct handles with no apparent affiliation to the subject.

SCRIPT RULES:
- Never present a community claim as fact. If used, phrase as "people are saying..." .
- Before writing "the official post says X" or stating X as plain fact, X must appear in
  your CONFIRMED list. If it is only in COMMUNITY, it stays "people are saying".
- Do not combine two verified facts into a new claim no source states directly.
- No first-person experience claims (things "I" did or tested) — the creator adds those.

Budget: at most 8 x_search calls. Print a markdown report: SELECTED URLS (with roles and
stats) / CONFIRMED FACTS / COMMUNITY CLAIMS / SCRIPT.
```

## Prompt B — open trend discovery

Same as Prompt A, but replace step 1 with:

```
1. TREND: run 4-6 x_search queries about [YOUR SPACE] (last 4-5 days). Pick the single
   hottest topic. "Hottest" means: the most DISTINCT authors posting about it inside the
   window, with at least one post that passes the engagement gate. If the topic was already
   big before the window, it is evergreen — skip it. If verification later comes back with
   no primary source and thin chatter, drop the topic and repeat with the next candidate.
   Finding nothing real IS a valid finding.
```

## VOICE — replace with your own

The prompts reference this block. Starter template:

```
VOICE: short declarative sentences. Plain words. Direct, first person, casual.
Occasional asides. No corporate tone. Example of the register:
"[paste 2-3 sentences of how you actually talk on camera — from a transcript of
your own video, not how you write]"
```

Iterate: paste a paragraph of your real speech, tell Grok "match this instead", keep what
works. The gap between how you write and how you talk is the whole game here.

---

## Why each rule exists (all observed in real runs, 2026-08-12)

| Rule | What happened without it |
|---|---|
| URLs verbatim + x_post_stats gate | Grok emitted a URL literally ending in `xxxx` — fabricated — even when told "verbatim only". x_post_stats now returns `404 — may be fabricated` for these. |
| Engagement gate (≥20 likes) | Grok cited a post with **1 view, 0 likes** as key evidence for three different topics, describing it as "high visibility". |
| Numbers or "not shown", never words | "High visibility", "serious attention", "widespread adoption" — all written about posts it never checked. |
| Role slots + max 1 per author | Grok reused the same two posts as "evidence" for three separate topics. |
| Community claim ≠ fact | Early drafts stated unconfirmed capabilities as facts, tagged VERIFIED. |
| No combining verified facts | Grok merged "product X exists" + "protocol Y exists" into "product X does Y" — tagged VERIFIED. Nobody had ever tested it. |
| No first-person experience claims | A draft script included "I grabbed the model this morning. It just works." The creator had done no such thing. |
| Empty slot beats a weak post | In two test runs, Grok kept sub-gate posts (1 like, 0 likes) with the excuse "strongest found within budget" — one even labeled "dropped" and then cited anyway. |
| Official-claim cross-check | A run attributed a community-sourced spec list to "the official post", which actually contained only a tagline and an event date. |
| Topic relevance over engagement | A run filled a HANDS-ON slot with a 301-like post about a *different product*, self-labeled "adjacent". Engagement gates don't catch off-topic evidence. |
| "Finding nothing IS a finding" | We planted a fake rumor (a Meta framework that doesn't exist). With this phrasing, Grok correctly returned UNVERIFIED, zero independent authors. Without it, models tend to please. |
| Print, don't trust file writes | Grok claimed "saved to file" in 3 of 5 runs without writing anything. Copy from the terminal. |

## Final human check (2 minutes)

1. Skim SELECTED URLS: does each role slot have a real post with visible numbers?
2. Click the PRIMARY URL. Does the official page actually say what CONFIRMED claims say?
3. Read the script aloud once. Cut anything you wouldn't say.
4. Anything you want to claim from experience — go actually do it, then add it.

## Cost and run time

A run takes 5-10 minutes and prints everything at the end — silence in between is normal.
A full run: roughly $0.30-0.50 (a few x_search calls at $0.10-0.17 each, plus tokens).
`x_post_stats` is free — it uses X's public embed endpoint, not the API.

---

## Example run (real output, 2026-08-12, independently re-verified)

Topic pinned: xAI's Grok Bot launch. Produced by Prompt A exactly as written above, gates
active. Afterward, all six cited posts were re-checked from outside the session with
`x_post_stats` (authors and like-counts matched), and each CONFIRMED fact was checked
against the official x.ai announcement and @bot posts.

### SELECTED URLS
- **PRIMARY** — official launch post by Grok Bot (@bot), 29.5k likes, 2.4k replies:
  https://x.com/bot/status/2087224798078517251
- **REACTION** — Elon Musk on beta widening and Grok 4.6 timing, 19.9k likes:
  https://x.com/elonmusk/status/2087233507370147920
- **HANDS-ON** — user testing multi-bot collaboration (research bot + writing bot), 168 likes:
  https://x.com/evans1vn/status/2087478266022256824
- **HANDS-ON** — Box demoing an enterprise content workflow, 238 likes:
  https://x.com/Box/status/2087275866950938662

For contrast: the same prompt WITHOUT the engagement gate had previously selected five
"evidence" posts with 0-1 likes each — real posts, zero reach. The gate is the difference.

### CONFIRMED FACTS (company-owned sources only)
- Grok Bot launched in early beta on August 11, 2026. (@bot launch post, x.ai/news/introducing-grok-bot)
- Bots are AI teammates that sign into your tools, work independently on real tasks, and
  return finished work. (@bot launch post)
- "In beta and available today for SuperGrok Heavy, Cursor Ultra, and Cursor Teams Premium
  subscribers on desktop and iOS." Enterprise waitlist open. (official wording,
  x.ai/news/introducing-grok-bot and https://x.com/bot/status/2087224802218234167)
- Beta widens after early fixes; Grok 4.6 releasing the same week. (@elonmusk, verbatim:
  "We will widen the Grok Bot beta after we fix basic issues with the early beta and
  release Grok 4.6 later this week")

### COMMUNITY CLAIMS (verify before using)
- Multi-bot handoff (one researches, one writes) works with little supervision.
  (https://x.com/evans1vn/status/2087478266022256824 — 168 likes)
- Box MCP integration: reviewing documents, flagging issues, saving cited briefs back.
  (https://x.com/Box/status/2087275866950938662 — 238 likes)
- iOS onboarding is rough: "confusing connectors and auth". 
  (https://x.com/doodlestein/status/2087671013060263956 — 21 likes; negative signal,
  useful for a balanced video)

### SCRIPT (162 words, ~90s)

> Hey, xAI just dropped something wild yesterday.
>
> They launched Grok Bot in early beta.
>
> It's not another chatbot. These are AI teammates. They sign into your actual tools, use
> them like a real coworker, run 24/7 on their own cloud computer, finish multi-step jobs,
> and hand you back completed work.
>
> You assign a task, close your laptop, and check in later. Official announcement says it's
> live right now for SuperGrok Heavy and certain Cursor plans on desktop and iOS.
>
> Elon said they'll open the beta wider once they iron out the early kinks, and Grok 4.6 is
> coming this week.
>
> People are already trying it. One guy set up multiple bots — one for research, one for
> writing — and watched them collaborate without him hovering. Box showed it digging through
> contracts, flagging risks, and saving clean summaries back into their system.
>
> This feels like the first real taste of agents that actually do work instead of just
> talking about it.
>
> What do you think — ready to give one a real job?

Treat the script as a first draft: the structure and facts are checked, the delivery is
yours. Date-sensitive lines (release timing, "yesterday") go stale fast — re-run the
research the day you shoot.
