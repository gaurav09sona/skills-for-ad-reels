---
name: short-form-video-ad-qa
description: 27-point QA checklist for any brand's video ad script. Catches every structural, emotional, and copy error before production.
version: 1.0.0
metadata:
  hermes:
    tags: [copywriting, video-ads, short-form, qa, review]
    related_skills: [short-form-video-script-writer, short-form-video-ad-arc, short-form-video-ad-proof]
---

# Short-Form Video Ad QA (all brands)

Run a full QA check on a completed video ad script before production. Catch every structural, emotional, and copy error before money is spent on filming. The mistakes that kill ad performance are almost always invisible to the person who wrote the script.

**Run this skill after the script writer and before production.**

## Read first (copy library)

`library/fundamentals/`
- `14-words-that-kill-conversions.md`
- `19-future-pacing.md`
- `20-rhythm-and-flow.md`

## How to run the review

1. Read the complete script from start to finish once without stopping. Get the full emotional experience.
2. Then run through every red flag category below.
3. Flag every violation with: [FLAG: Category] + the specific line/beat + why it's a problem + suggested fix.
4. At the end, produce an overall QA score and a PASS / REVISE / REWRITE verdict.

---

## Red Flag Category 1: Hook Failures

### RF-01: Hook Too Long
**Rule:** Hook must be complete in 5 seconds. At normal speaking pace that is 15-20 words maximum.
**Check:** Count the words in the hook VO. If more than 20, it's too long.
**Fix:** Cut to the single most alarming or curious element. Drop all context from the first line. Context comes in beat 2.

### RF-02: Hook Doesn't Work on Mute
**Rule:** 30-40% of viewers watch on mute. If the on-screen text in the first frame doesn't create the same open loop as the VO, half the audience is already gone.
**Check:** Cover the VO column. Read only the on-screen text for the first 5 seconds. Does it stop a scroll?
**Fix:** Rewrite the caption to carry the full emotional weight independently. VO and caption reinforce each other. They don't depend on each other.

### RF-03: Hook Opens With the Brand or Product Name
**Rule:** Cold audiences don't care about the brand yet. Opening with "[Brand] is a [product] that..." is an immediate skip signal.
**Exception:** Level 5 retargeting ads where the brand IS the hook.
**Fix:** Start with the viewer's situation, fear, or question. Brand enters later.

### RF-04: Hook Is Vague or Generic
**Rule:** "Being a [audience type] is hard" or "Are you worried about [problem]?" are ignored because they describe everyone and no one.
**Check:** Could this exact hook run for any product in this category? If yes, it's not specific enough.
**Fix:** Add a specific detail from the Language Mining Report: an age, a situation, a behavior, a time of day. Pull verbatim from customer language.

### RF-05: Hook Doesn't Connect to the Arc
**Rule:** The hook creates an expectation. The ad must pay it off. If you open with "3 red flags of [hidden problem]" but the ad pivots to testimonial content without addressing those 3 flags, the viewer feels cheated.
**Check:** Does the arc deliver on the specific promise made in the hook?
**Fix:** Audit every hook element. Each open loop created in the hook must close somewhere in the ad.

---

## Red Flag Category 2: Arc and Structure Failures

### RF-06: Product Enters Before Emotional Readiness
**Rule:** The product is relief. Relief only feels like relief after pain.
**Check:** At what percentage of runtime does the product first enter? Match against the awareness level window from the structure skill.
- Level 1: entry before 50% → FLAG
- Level 2: entry before 35% → FLAG
- Level 3: entry before 20% → FLAG
- Level 4: entry before 10% → acceptable
**Fix:** Move product introduction back by adding more agitation beats.

### RF-07: Missing or Weak Pivot Sentence
**Rule:** The pivot is a single, clean, emotionally resonant sentence that marks the end of the problem phase and the opening of the hope phase. Without it, the tone shift feels jarring.
**Check:** Find the pivot. Is it one sentence? Does it feel like a breath of relief? Does it signal the turn without mentioning the product?
**Fix:** Rewrite as one sentence. Remove any product mention. Increase emotional resonance. "But there's something most people never find out" beats "But there's a solution."

### RF-08: Guilt Peak Is Absent or Buried
**Rule:** The guilt peak is the emotional engine of the ad. It's the moment the viewer goes from "this is interesting" to "I need to act on this." Every Level 1-3 ad must have one.
**Check:** Find the specific line where the viewer would feel "I might be failing [the person or outcome I care about]." If this line doesn't exist, the ad has no engine.
**Fix:** Insert a specific, first-person guilt statement using real customer language from the Language Mining Report. See also `references/qa-symptom-compression.md` for what happens when this line gets cut in revision.
**Compression risk:** If any revision pass removes or compresses the symptom stack, re-check RF-08 immediately. See `references/qa-symptom-compression.md`.

### RF-09: Arc Doesn't Escalate
**Rule:** Emotional intensity must increase from beat to beat until the pivot. Flat arcs produce flat performance.
**Check:** Rate each beat 1-10 for emotional intensity. Does it go up to the pivot, drop cleanly at the pivot, then rebuild through proof to a confident CTA? Or does it plateau?
**Fix:** Find the flat beat. Either intensify it with more specific language or visuals, or cut it and tighten the pacing.

### RF-10: Proof Arrives Before Trust Is Established
**Rule:** Statistics and testimonials only work after the viewer trusts the source. Running a scale stat in the first 15 seconds of a cold audience ad means it's ignored.
**Check:** Is there any proof type in the first 30% of a Level 1-2 ad? If yes, it's likely premature.
**Fix:** Move proof to after the mechanism explanation. Let the viewer understand WHY something works before you tell them how many people it worked for.

---

## Red Flag Category 3: Copy Quality Failures

### RF-11: Brand Voice Detected (Not Customer Voice)
**Rule:** Every line must pass the "1AM private group" test. Would a real, exhausted customer say this exact phrase to another customer in a private group?
**Check:** Scan for these brand voice markers:
- "clinically validated" / "scientifically formulated" / "supports healthy [outcome]"
- "[Product] may help..." / "[Product] is designed to..."
- Any phrase ending in "-tion" that could be replaced with a real human verb
- Any sentence starting with "Introducing..." outside of the product intro beat
**Fix:** Replace with the customer language equivalent from the Language Mining Report.

### RF-12: Vague Language Where Specific Language Exists
**Rule:** Every vague word is a missed opportunity for credibility.
**Check:** Find every instance of "a while," "some improvement," "really helped," "a lot," "many customers," "great results."
**Fix:** Replace with specific. A time period. A dollar amount. A milestone. A number. Pull real data from the client folder.

### RF-13: Em-Dash Usage
**Rule:** Never use em-dashes. They are a brand/AI voice tell that signals the copy wasn't written by a real person.
**Check:** Search the script for "--" or the em-dash character.
**Fix:** Replace with periods, commas, or line breaks.

### RF-14: Buyer Is Blamed (Even Implicitly)
**Rule:** The villain is always third-party. The buyer is always doing their best with the information they had. Any line that implies the buyer could have prevented this through different behavior is a script killer.
**Check:** Scan for any sentence where the viewer's action or inaction is the cause of the problem.
**Fix:** Shift blame to the environment, the industry, the product category, or the information gap. Never the person watching.

### RF-15: Mechanism Is Claimed But Not Proven
**Rule:** "[Ingredient] does [outcome]" is a claim. "[Ingredient]'s [specific physical property] [does specific physical thing] to [specific part of the body/system]" is a mechanism. The more specific the mechanism, the more believable the claim.
**Check:** Find every mechanism statement. Is it specific enough to be falsifiable? Does it explain what physically happens and why it works differently?
**Fix:** Use the mechanism language from the client's allowed claims (see `brands/<brand>/BRAND.md`). Add one concrete analogy to make the mechanism human.

---

## Red Flag Category 4: Proof Failures

### RF-16: Proof Is Generic and Unattributed
**Rule:** "Thousands of customers have seen results" is meaningless. "Sarah M. - she'd had [problem] for [duration]. [Day X], [specific thing happened]" is powerful.
**Check:** Find every social proof or testimonial statement. Does it include a name (or initial), a specific timeline, and a specific result?
**Fix:** Replace generic proof with a specific named testimonial from the client's real customer base.

### RF-17: More Than 3 Proof Types in One Ad
**Rule:** More than 3 proof types feels defensive and disorganized. The viewer stops trusting when you try too hard to convince them.
**Check:** Count the distinct proof types used. If more than 3, identify which are lowest impact.
**Fix:** Cut the weakest 1-2 proof types. Deepen the remaining ones.

### RF-18: Risk Removal Is Absent or Buried
**Rule:** For any ad targeting Level 2-4 audiences (buyers who've been burned before), a money-back guarantee or trial offer is mandatory. Burying it in small text at the end is not sufficient.
**Check:** Is the risk removal stated clearly in the VO? Is it in the CTA beat, not just a visual footnote?
**Fix:** Move risk removal to the CTA beat with explicit VO: "[Duration]-[day/week] money-back guarantee. See what changes, or don't pay."

---

## Red Flag Category 5: CTA Failures

### RF-19: Weak or Passive CTA
**Rule:** "You can check out the link below" is not a CTA. "Click the link below, [duration] guarantee, [emotional reason to act now]" is a CTA.
**Check:** Does the CTA include a specific action verb, risk removal, and emotional resonance (why to act now, not later)?
**Fix:** Rewrite with: [action verb] + [what they're clicking to get] + [risk removal] + [emotional close].

### RF-20: CTA Energy Doesn't Match Arc Energy
**Rule:** If the arc builds to high emotional intensity, a flat "shop now" CTA deflates the entire build. If the arc is casual/lifestyle, a hard-sell urgency CTA feels jarring.
**Check:** What emotional state is the viewer in at the end of the arc? Does the CTA language match that state?
**Fix:** Match CTA energy to arc close. Emotional arc means emotional CTA close. Offer arc means direct and urgent CTA.

### RF-21: No Urgency Reason (When Urgency Is Used)
**Rule:** Fake urgency ("limited time offer!" with no actual deadline) is detected by experienced buyers and destroys trust. Any urgency used must be genuine and specific.
**Check:** Is there urgency in the CTA? If yes, what is it specifically and is it real?
**Fix:** Either use genuine scarcity (limited production run, seasonal discount, new customer only) or remove urgency language and replace with an emotional reason to act.

---

## Red Flag Category 6: Visual/Production Failures

### RF-22: Visual and Audio Contradict Each Other
**Rule:** The visual must reinforce the audio in the same emotional direction. Showing a positive visual while the VO talks about a problem creates dissonance that breaks trust.
**Check:** For each beat, does the visual emotion match the VO emotion?
**Fix:** Align visual stage directions with the emotional arc beat they serve.

### RF-23: Product Not Shown Within 2 Seconds of Being Named
**Rule:** The moment the product is mentioned verbally, it must appear on screen. Viewers who are ready to buy need to see what they're buying immediately.
**Check:** In the product introduction beat, does the visual direction show the product within 2 seconds of the first verbal mention?
**Fix:** Adjust visual staging notes to show product label plus product in use within the same beat as the verbal introduction.

### RF-24: Talking Head Runs Longer Than 15 Seconds Without B-Roll
**Rule:** Unbroken talking head footage loses 20-30% of viewers between 10-15 seconds. B-roll breaks the visual monotony while the VO continues.
**Check:** Identify any talking-head sequence longer than 15 seconds without a visual cut.
**Fix:** Insert a B-roll cut every 10-12 seconds during talking head sections. The VO continues; only the visual changes.

---

## Red Flag Category 7: Language Quality Failures

### RF-25: Ad-Smell Language Detected
**Rule:** Certain phrases instantly signal "this is an ad" and cause the viewer's guard to go up.
**Check:** Scan the entire script for:
- "Game changer" / "Life changing" / "This product is amazing"
- "I was skeptical at first..." (as an opener: too common, too fake)
- "I can't believe it actually works"
- "Best decision I ever made"
- Corporate speak: "clinically validated," "scientifically formulated," "industry-leading," "proprietary blend"
- Weak modifiers: "very," "really," "just," "kind of," "sort of"
- "I think" / "I feel like" (hedging)
- "Honestly" / "To be honest" (implies everything else wasn't)
**Fix:** For every flagged phrase, replace with specific customer language or cut it. Reference: `library/fundamentals/14-words-that-kill-conversions.md`

### RF-26: Future Pacing Beat Is Absent or Weak
**Rule:** Future pacing is required in every problem-solution arc ad. It must appear between the proof stack and the CTA.
**Check:**
1. Does a future pacing beat exist? If not → FLAG HIGH
2. If it exists, does it include all 4 required elements?
   - Specific time and place ("7:14am, Tuesday")
   - Sensory detail (what they see, hear, feel)
   - Another person's reaction (the moment someone else notices the change)
   - New normal statement ("That's just Tuesday now.")
3. Does it trigger a physical response when read aloud? If you feel nothing, it's too abstract.
**Fix:** If missing, insert before the CTA. If weak, add the missing element. The "another person reacts" moment is usually what's missing. Reference: `library/fundamentals/19-future-pacing.md`

### RF-27: Rhythm Failure
**Rule:** Great video copy has natural rhythm. A mix of short punchy sentences and longer flowing ones. Rhythm drives edit pace and viewer engagement. Flat, monotonous rhythm causes drop-off.
**Check:** Read the entire script out loud. Mark any section where:
- Three or more consecutive short sentences feel choppy or robotic
- Three or more consecutive long sentences feel exhausting or hard to follow
- You run out of breath mid-sentence
- You stumble over phrasing
- You could naturally stop watching without feeling interrupted
**Fix:**
- Choppy section: add one flowing sentence that connects the punchy lines
- Dense section: break after every 2-3 long sentences with a 3-5 word punch
- Stumble: rewrite that phrase. If it's hard to say, it's hard to hear.
- Drop-off point: add a bucket brigade or open loop
Reference: `library/fundamentals/20-rhythm-and-flow.md`

---

## QA scoring

After running all checks:

```
## QA REPORT - [Brand]

Script Title: [Working title]
Date: [Date reviewed]
Reviewer: the short-form writer

Red Flags Found:
| Code  | Category | Severity    | Line/Beat                         | Issue             | Suggested Fix     |
|-------|----------|-------------|-----------------------------------|-------------------|-------------------|
| RF-XX | [Cat]    | HIGH/MED/LOW| [Beat #, timestamp, specific line]| [What's wrong]    | [How to fix]      |
[List all flags found]

Red Flags Clear:
[List all RF codes that were checked and passed]

Overall Score: [X / 27 checks passed]

Verdict:
- PASS - Ready for production (0-2 LOW flags only)
- REVISE - Specific beats need work (3-5 flags, no HIGH flags)
- REWRITE - Structural issues (any HIGH flag, or 6+ total flags)

Priority Fixes (if REVISE or REWRITE):
1. [Most critical fix: usually arc/structure or guilt peak]
2. [Second most critical]
3. [Third most critical]
```

---

## The final read-aloud test

After all flags are addressed, read the script out loud from start to finish at normal speaking pace. Time it.

Ask:
1. Did you feel something when the guilt peak hit?
2. Did you feel relief when the pivot came?
3. Did you want to know more when the product was introduced?
4. Did you trust the proof?
5. Did the CTA feel earned?

If yes to all 5: script is ready.
If no to any: return to the flagged section and revise.

Final check: send it to someone who isn't working on the project. Ask them to read it cold. What did they feel? Did they understand what the product does after reading it? If they say "what is this product again?" or "why would someone need this?" there's a gap in the awareness education. Revise before production.
