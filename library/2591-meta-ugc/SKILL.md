---
name: meta-ugc
description: "UGC (user-generated content) creator brief generator for Meta ads. Reads brand-profile.json and campaign-brief.md to produce a creator persona, script outline, shot list, do's/don'ts, deliverable specs, and disclosure/branded-content compliance requirements. Outputs creator-brief.md. Run after /meta-ads create when the campaign calls for creator/UGC-style video rather than studio-produced assets. Triggers on: UGC brief, creator brief, influencer brief, user generated content, creator script, UGC video, briefing a creator, TikTok-style ad, or authentic-style video ad."
user-invokable: true
tested_date: 2026-09-12
tested_with: claude-code v2.x
---

# Meta UGC: Creator Brief Generator

UGC-style creative — a real person, handheld camera, native-feeling delivery
— consistently outperforms studio-produced video on Reels and Stories
precisely because it doesn't read as an ad. This skill turns brand DNA and a
campaign concept into a brief a creator (or an internal team shooting in that
style) can actually execute, without losing the brand's voice or breaking
Meta's disclosure requirements.

Operates under the **10-Principle Thinking Framework**
(`meta-ads/references/thinking-framework.md`) — LISTEN to the brand voice
before writing the creator's dialogue; CREATE a brief specific enough to
shoot from, not a vague mood board.

## Quick Reference

| Command | What it does |
|---------|-------------|
| `/meta-ads ugc` | Full creator brief → `creator-brief.md` |
| `/meta-ads ugc --count 3` | Generate 3 distinct creator briefs (different angles/personas) |

## Process

### Step 1: Gather Inputs

Look for `brand-profile.json` and `campaign-brief.md` in the current directory.
- **Both found**: use the brand voice/audience from the profile and the
  concept(s) from the campaign brief as the basis for the creator angle.
- **campaign-brief.md missing**: ask which concept/offer/angle the UGC should support.
- **brand-profile.json missing**: ask for brand name, voice (3 words), and target audience.

### Step 2: Define the Creator Persona

For each brief, define:
- **Who** they should read as (age range, life context relevant to the product — not
  a demographic quota, a *relatable narrator* for the target audience)
- **Relationship to the product**: first-time user reacting honestly, existing
  customer explaining why they kept buying, or a "friend recommending it" framing
- **Tone**: match the brand voice axis from `brand-profile.json` but pushed toward
  conversational/unscripted — UGC that sounds like ad copy read aloud fails

### Step 3: Write the Script Outline

Structure every UGC script around a hook-first, native pacing:
1. **Hook (0-3 sec)**: pattern interrupt or direct address — see `meta-hook` for
   dedicated hook-script generation if the user wants multiple hook variants tested
2. **Problem/context (3-8 sec)**: the relatable situation, stated plainly
3. **Product moment (8-20 sec)**: honest demonstration or reaction — show, don't pitch
4. **Payoff/proof (20-25 sec)**: the specific result, in the creator's own words
5. **CTA (last 3-5 sec)**: casual, native phrasing ("linked below," "I'll drop it") not a hard sell

### Step 4: Shot List & Deliverable Specs

Specify what the creator needs to actually deliver:
- Raw, unedited clips (preferred — gives the team control over cutdowns) vs.
  a fully edited final file
- Vertical 9:16, handheld/phone-shot look — no gimbal-smooth or studio lighting
- Minimum clip count and duration per beat above, so editors have coverage
- Audio: on-camera dialogue preferred over voiceover-only for authenticity

### Step 5: Disclosure & Compliance

Every paid creator collaboration must be tagged correctly before it runs as an ad:
- Use Meta's **Branded Content tool** to tag the brand partnership, or include
  a clear **#ad** / **#sponsored** disclosure per FTC guidance if run as organic-then-boosted
- If whitelisting the creator's handle to run as an ad from their account, confirm
  **Partnership Ads** / creator permissions are granted before the ad is built
- Note usage rights and term length in the brief so there's no ambiguity later

## creator-brief.md Format

```markdown
# Creator Brief: [Concept Name]
**Brand:** [brand_name]
**Campaign concept reference:** [from campaign-brief.md, or "standalone"]

## Creator Persona
[who they should read as, tone, relationship to product]

## Script Outline
**Hook (0-3s):** [line or direction]
**Problem/context (3-8s):** [direction]
**Product moment (8-20s):** [direction]
**Payoff/proof (20-25s):** [direction]
**CTA (last 3-5s):** [line or direction]

## Shot List
- [ ] [clip 1 description, min duration]
- [ ] [clip 2 description, min duration]
[...]

## Do's and Don'ts
**Do:** [3-5 bullets — natural lighting, hold product visibly, speak in first person]
**Don't:** [3-5 bullets — no scripted-sounding lines, no studio lighting, no on-screen brand claims that need substantiation]

## Deliverable Specs
- Format: [raw clips / edited final]
- Orientation: 9:16 vertical
- Minimum clips: [N]
- Audio: on-camera dialogue

## Compliance
- Disclosure method: [Branded Content tool tag / #ad]
- Usage rights: [organic only / whitelisted as paid ad / duration]
```

## Quality Gates

- Never write a script that reads like ad copy in quotation marks — direction over dialogue, let delivery stay natural
- Every brief must include the disclosure/compliance section — a UGC ad without a branded-content tag is a policy risk, not just a best practice
- If `--count` > 1, each persona/angle must be genuinely distinct (different life context or product relationship), not a rewording — this also protects Andromeda creative diversity scoring downstream
