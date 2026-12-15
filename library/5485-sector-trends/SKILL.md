---
name: sector-trends
description: "Use this skill to run a trends and workflow intelligence sweep across creative production sectors: spatial computing, experiential/immersive, VFX/animation, virtual production, and creative production. Surfaces AI tool launches, production workflow changes, hiring market intelligence, industry opinion and debate, research data, notable creative output, and events. PLUS differentiated signals from primary sources: regulatory/policy changes, project greenlights/awards/tenders, and conference signals (speakers, exhibitors, sponsors). Covers UK, US, and Singapore/APAC markets (excluding India and Pakistan). Triggers: 'run the trends sweep', 'what tools launched this week', 'AI tools creative production', 'creative production trends', 'what's changing in creative tech', 'sector trends', 'run the trends search', 'hiring trends creative', 'industry opinion'. Do NOT use for hard news like acquisitions, senior hires, project wins, or structural shifts (use industry-moves for those)."
---

# Sector Trends — WHAT Is Changing (v2)

## Purpose

Surface the trends, tools, workflows, opinion, research, and creative output that help a senior leader in creative production understand what's changing in their industry. This skill answers: what tools just launched, how are workflows shifting, what are people debating, and what data should inform decisions.

This skill has TWO layers:
1. **Trade press layer** — news searches for reported trends and developments
2. **Primary source layer** — differentiated signals from government sites, conference programmes, and project databases that surface changes BEFORE they hit the trades

Both layers write to the same Notion database. The newsletter-content-creator skill then drafts the newsletter from approved items.

---

## FPZ Sectors (search scope)

Every query targets one or more of these five sectors.

1. **Spatial Computing**: mixed reality, spatial computing, immersive, AR, VR, XR, real-time 3D
2. **Experiential & Immersive**: brand activations, museums, immersive experience, theme parks, interactive exhibitions, brand experiences, themed attractions
3. **VFX & Animation**: storyboarding, keyframe, VFX, visual effects, gaussian splats, compositing, CG, pipeline, post-production
4. **Virtual Production**: VP, technical production, LED stage, real-time environments, LED volumes, ICVFX, in-camera VFX
5. **Creative Production**: production studios, creative technology, creative tech, technical production, content production, campaign delivery

## Markets

UK, US, Singapore/APAC. **Exclude India and Pakistan from all searches.**

---

## Boundary with industry-moves

sector-trends covers **WHAT** is changing: tools, workflows, opinions, data, policy, events.
industry-moves covers **WHO** is moving: acquisitions, senior hires, project wins, studio openings/closures, structural shifts.

**Decision rule:** If the story is primarily about a company or person making a move, it belongs in industry-moves. If the story is primarily about a tool, workflow, trend, opinion, or data point, it belongs here.

If an item sits on the boundary (e.g. a studio launches an AI workflow AND opens a new division), write it to whichever database captures the PRIMARY signal. Do not write to both.

---

## Search Budget & Priority Tiers

**Total budget: 40–50 web_search calls per sweep.**

Searches are organised into three priority tiers. Always complete Tier 1 before starting Tier 2. Only run Tier 3 on its designated cadence.

| Tier | Categories | Budget | Cadence |
|------|-----------|--------|---------|
| Tier 1 (must-run) | AI Tools & Workflows, Industry Opinion & Research, Hiring Intelligence | 20–25 calls | Every sweep |
| Tier 2 (run if budget allows) | Spatial/Experiential Trends, Production & Creative Tech, Creative Output | 12–18 calls | Every sweep |
| Tier 3 (monthly only) | Regulatory & Policy, Conference Signals, Tenders & RFPs | 8–12 calls | First sweep of each month |

If a sweep is running short on budget after Tier 1, allocate remaining calls to whichever Tier 2 category had the strongest results in the previous sweep. Skip Tier 3 entirely unless it's the monthly run.

---

## Execution Protocol

### Step 1: Clarify scope (if not already defined)

Before searching, confirm:
- **Time window**: Default to 7 days unless specified
- **Output format**: Briefing (default), numbered list, or raw results
- **Monthly run?**: If yes, include Tier 3 searches

If the user says "run the trends sweep" or similar, skip clarification and proceed with defaults.

---

### Step 2: Check Notion for existing entries

Before running any searches, query the Industry Moves Notion database (database ID: `ca4c2ad3-f771-4a7a-9d53-241cf30ca77a`) for items with a Briefing Date within the current time window.

**Purpose:** Avoid writing duplicate items. Keep a mental register of headlines and source URLs already in the database. If a search result matches an existing entry, skip it.

---

## LAYER 1: Trade Press Searches

### Query Design Rules

Claude's web_search tool is not Google Advanced Search. Queries must follow these rules:

1. **Keep queries to 3–6 words.** Shorter queries return better results than long Boolean strings.
2. **No OR operators.** Run separate queries for distinct terms rather than combining with OR.
3. **No quoted phrases unless essential.** Use quotes only for proper nouns or two-word technical terms (e.g. "virtual production", "LED stage").
4. **No date strings in queries.** Adding "March 2026" or "this week" to a query degrades results. Rely on the search tool's recency ranking and verify dates in Step 5.
5. **One concept per query.** Each query should target one specific angle, not three ideas crammed together.
6. **Use natural language.** Write queries the way a knowledgeable person would type them into a search bar.

**Good query examples:**
- `Runway new features 2026`
- `AI rotoscoping VFX workflow`
- `creative technology hiring trends UK`
- `"virtual production" AI tools`
- `generative AI advertising debate`

**Bad query examples (do NOT use):**
- `Runway OR Midjourney OR "Stability AI" OR Pika new release launch update "creative" OR "production" "this week" March 2026`
- `"VFX" OR "visual effects" OR "compositing" AI workflow production case study "this week" March 2026`

---

### Step 3: Run Tier 1 searches

#### TIER 1A: AI Tools & Workflows (8–10 calls)

Target: New AI tools, model releases, platform updates, and real production case studies showing AI in creative workflows.

**AI tool launches and updates:**
1. `Runway Midjourney Pika new release 2026`
2. `generative AI creative production tool launch`
3. `AI video generation tool update 2026`
4. `Unreal Engine Unity AI features update`
5. `OpenAI Google Anthropic creative production`

**AI in production workflows (case studies, not announcements):**
6. `AI VFX workflow case study production`
7. `"virtual production" AI real-time workflow`
8. `AI generative content brand experience`
9. `creative technology AI workflow delivered`

**APAC coverage:**
10. `Singapore APAC creative production AI`

**Adaptive queries:** If any of the above return strong signals about a specific tool, company, or workflow, run 1–2 follow-up queries to get deeper detail. These count against the Tier 1 budget.

---

#### TIER 1B: Industry Opinion & Research (6–8 calls)

Target: What senior people are arguing about. Reports, surveys, benchmarks. Editorial and opinion pieces from credible sources.

**Opinion and debate:**
11. `generative AI advertising debate ethics`
12. `creative director AI opinion editorial`
13. `VFX animation industry AI future debate`
14. `AI replacing creative jobs debate 2026`

**Research and data:**
15. `creative production industry report 2026`
16. `VFX animation market report forecast`
17. `Gartner Forrester McKinsey creative AI report`

**Adaptive:** If a strong report or opinion piece surfaces, WebFetch the source to extract key data points for the Notion entry. This is worth the extra call.

---

#### TIER 1C: Hiring & Recruitment Intelligence (4–5 calls)

18. `creative technology hiring trends 2026`
19. `AI specialist hiring VFX production demand`
20. `creative tech recruitment market UK`
21. `Singapore APAC creative tech recruitment`
22. `AI leadership hiring creative agencies`

---

### Step 4: Run Tier 2 searches (if budget allows)

#### TIER 2A: Spatial Computing & Experiential (4–6 calls)

23. `spatial computing mixed reality news 2026`
24. `immersive brand activation interactive exhibition`
25. `XR enterprise experience new project`
26. `Singapore APAC immersive spatial computing`
27. `themed attraction immersive venue technology`

---

#### TIER 2B: Production & Creative Technology (4–6 calls)

28. `VFX studio news technology pipeline`
29. `"virtual production" "LED stage" news 2026`
30. `neural rendering gaussian splat creative`
31. `AI storyboarding keyframe animation tool`
32. `creative technology innovation production`
33. `APAC VFX animation creative technology`

---

#### TIER 2C: Creative Production Output (3–4 calls)

**Note:** Only include items here that are about the WORK, not the company making it. Campaign wins and studio openings belong in industry-moves.

34. `creative production campaign launch award 2026`
35. `VFX animation rebrand creative output`
36. `APAC creative production campaign award`

---

### Step 4b: Regional gap-fill (2–4 calls)

After Tiers 1 and 2, check whether UK, US, and Singapore/APAC are all represented in results. If any region is underrepresented, run targeted queries:

37. `UK creative technology AI news`
38. `UK VFX post-production news 2026`
39. `US VFX studio creative technology news`
40. `Singapore creative technology experiential`

Only run whichever of these fills an actual gap. Do not run all four by default.

---

## LAYER 2: Primary Source Signals

These searches target primary sources rather than trade press. Run Tier 3 on the first sweep of each month only. If the user explicitly requests primary source signals, run regardless of cadence.

### Step 4c: Run Tier 3 searches (monthly cadence only)

#### SIGNAL MODULE D: Regulatory & Policy (4–5 calls)

Target: Government consultations, copyright rulings, AI regulation, tax incentives, trade body responses affecting creative production.

41. `UK government AI copyright creative industries`
42. `US Copyright Office AI ruling 2026`
43. `EU AI Act creative production`
44. `Singapore AI governance creative content`
45. `BECTU "UK Screen Alliance" VES AI policy`

---

#### SIGNAL MODULE E: Projects & Awards (3–4 calls)

**Boundary note:** Project wins (Company X wins brief from Client Y) belong in industry-moves. This module covers PATTERNS in project spend and industry awards as trend signals.

46. `BFI Channel 4 BBC commission production 2026`
47. `immersive experiential award winner 2026`
48. `"D&AD" "Cannes Lions" BAFTA creative shortlist 2026`

---

#### SIGNAL MODULE F: Conference Signals (2–3 calls)

Target: Speaker announcements, exhibitor lists, session themes at upcoming key events. Only valuable when an event is within 8 weeks.

**Before searching, check:** Is there a major industry event within the next 8 weeks? If not, skip this module entirely.

Key events to track: NAB Show, SIGGRAPH, Cannes Lions, GDC, ISE, SXSW, IBC, Adobe MAX, LBX Summit, Advertising Week.

49. `[event name] [year] speakers sessions programme`
50. `[event name] [year] exhibitors sponsors`

Replace `[event name]` with whichever event is upcoming. Do not search for events that are 3+ months away.

---

### Step 5: Date Verification

**Purpose:** Confirm every item falls within the time window before it enters Notion.

**Pragmatic approach (not exhaustive):**

1. **URL check:** Does the URL contain a date pattern (e.g. `/2026/03/22/`)? If yes and it's in window, PASS.
2. **Snippet check:** Does the search result snippet contain an explicit date? If yes and it's in window, PASS.
3. **Ambiguous items:** Only WebFetch the source if BOTH of these are true:
   - The item is strong enough to warrant inclusion (passes the quality filter in Step 6)
   - Neither URL nor snippet confirm the date
4. If the fetched page shows a date outside the window: **DROP**.
5. If the date is still unverifiable after fetching: **DROP**.

**Exception for primary source signals:** Conference listings and tenders are continuously updated. Verify the event is upcoming and the listing is current (not from a previous year). Note "listing verified active [date]" rather than a publication date.

**Budget discipline:** Do not spend more than 5 WebFetch calls on date verification per sweep. If you've used 5 and still have ambiguous items, drop them.

---

### Step 6: Evaluate and Filter

For each date-verified result, apply these filters in order:

1. **Sector match**: Must fall within one of the five FPZ sectors. Drop generic martech, PR industry, SaaS, talent agency stories.
2. **Signal strength**: Real developments and genuine signals only. Drop SEO content, listicles, "Trends for 2026" roundups, press releases with no substance, and content marketing dressed as journalism.
3. **Source quality ranking**:
   - **Tier A**: Government sites, conference organisers, company blogs, peer-reviewed research
   - **Tier B**: Trade press (Broadcast, Screen Daily, Variety, Campaign, The Drum, fxguide, befores & afters)
   - **Tier C**: Aggregators, newsletters, general tech press
   - **Drop**: Forums, social media posts, SEO farms, generic business press with no sector depth
4. **Geographic tag**: UK / US / Singapore / APAC / Global. Check for balanced coverage.
5. **Exclude India and Pakistan** results entirely.
6. **Boundary check**: If the item is primarily about a company move, senior hire, or structural shift, it belongs in industry-moves. Drop it from this sweep.
7. **Deduplication**: Check against the Notion entries retrieved in Step 2. If a matching headline or source URL already exists, skip.
8. **Senior leader test**: Would a senior leader in creative production find this useful for making decisions? If no, drop.

---

### Step 7: Write to Notion

Write all verified items to the Industry Moves Notion database (database ID: `ca4c2ad3-f771-4a7a-9d53-241cf30ca77a`).

For each item, set:

- **Headline**: Concise, factual headline. No clickbait. No "X is transforming Y" framing.
- **Summary**: 4–6 sentences with specific detail. Include names, numbers, and dates where available.
- **Why It Matters**: 2–3 sentences using the three-layer test:
  - **Delivery**: How does this change how work is made?
  - **Commercial**: What does this mean for what it costs or what clients pay for?
  - **Leadership**: What does this change about who you hire or what you decide?
  Answer ONE of these directly without stating the question. See `references/why-it-matters-framework.md` for full guidance and sector-specific framing.
- **Sector**: One of the five FPZ sectors or "Cross-Sector"
- **Market**: UK / US / Singapore / APAC / Global
- **Category**: AI in Production / Structural Shifts / Commercial Moves / Project Wins / Regulatory & Policy / Projects & Awards / Conference Signals
- **Status**: "Review"
- **Source URL**: Working URL to the primary source
- **Publication Date**: Confirmed date (or "Active listing" for conference/tender pages)
- **Briefing Date**: Today's date

---

### Step 8: Briefing Summary

After writing to Notion, provide a briefing to the user with:

1. **Sweep stats**: Total searches run, items found, items written to Notion, items dropped (with brief reason breakdown)
2. **Top signals**: The 3–5 strongest items, each with headline, sector, and a one-line "why it matters"
3. **Coverage gaps**: Any sectors or regions that returned thin results, with a note on whether this is a data gap or a genuine quiet week
4. **Tier 3 status**: Whether monthly signals were run, and if not, when they're next due

Keep the briefing tight. No more than 300 words unless results are exceptionally rich.

---

## Quality Standards

- Every item must have a working source URL
- Every item must be tagged with sector and market
- Clearly distinguish verified facts from editorial framing
- Never present unverified statistics or figures as fact
- Drop anything that doesn't pass the senior leader test
- UK English throughout

---

## Notes for Claude

- Run all Tier 1 searches before responding. Do not answer from training data alone.
- Layer 2 signals are most valuable when they haven't yet appeared in trade press. If something has already been widely covered, it's not a signal anymore — it's old news.
- If results are thin for a category, try 1–2 synonym queries before concluding nothing exists. Count these against the budget.
- Adapt briefing length to quality of results, not a fixed word count. A quiet week gets a short briefing.
- The audience is senior leaders in creative production. Write for them, not for a general reader. No hype, no breathlessness, no "transforming the industry" language.
- Exclude all results from India and Pakistan.
- Budget discipline matters. Track your search call count. If you're at 45 calls and haven't started Tier 2, that's fine — Tier 1 is the priority. If you finish Tier 1 in 18 calls, invest the surplus in deeper Tier 2 coverage.
- WebFetch sparingly. Use it for date verification of ambiguous strong items, and for extracting detail from high-value sources (reports, editorials). Do not WebFetch every result.
- Notion deduplication is not optional. Always check before writing. Duplicate entries degrade the newsletter pipeline.
