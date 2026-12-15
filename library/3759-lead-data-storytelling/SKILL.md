---
name: lead-data-storytelling
description: "Transform cluttered spreadsheets, dashboards, and quarterly decks into action-forcing executive visuals and narratives using Cole Nussbaumer Knaflic's Storytelling with Data 6-step process, Big Idea 3-Minute Storyboarding, Cleveland-McGill encoding hierarchy, 6-detent Clutter Guillotine (Gestalt principles), and 250ms preattentive visual attributes. Use when building board decks, client QBRs, executive KPI reviews, budget requests, or fixing unreadable BI charts so decision-makers see the takeaway in under 3 seconds."
---

# Executive Data Storytelling & Visual Declutter Protocol

> **Core Premise:** Never show raw data and hope the audience figures out what to do. Route the decision straight through the visual cortex's parallel **preattentive hardware** (position, length, muted context + single focal contrast) in under 250 milliseconds—and anchor every chart to one unmistakable **Big Idea** and call to action.

## When to Use

- Preparing a board deck, client Quarterly Business Review (QBR), investor update, budget request, or operational KPI briefing where decision-makers currently glaze over dense spreadsheets.
- A BI dashboard or slide deck is drowning in 3D pie charts, rainbow legends, heavy gridlines, rotated axis labels, and passive titles (`"Q3 Support Tickets"` instead of `"Unfilled Tier-2 Seats Drove a 42% Ticket Backlog Since May"`).
- Leadership debates what a chart "means" instead of deciding what action to take.
- You need to turn exploratory analysis (100 oysters opened) into clean **explanatory** storytelling (showing only the 2 pearls).

**When NOT to Use:**
- When doing raw statistical anomaly hunting and slice-and-dice exploratory discovery before you know what the story is (do exploratory analysis first; use this protocol for *explanatory* decision communication).
- When designing a B2B commercial sales reframe deck with zero empirical data visual focus (pair with `lead-challenger-teaching`).

## Problem Solved

Most business charts fail because they treat visual presentation as decoration rather than **human visual psychophysics**. When a slide packs 8 rainbow series, boxed legends, trailing decimals, and gridlines onto one canvas, the executive's working memory burns out decoding the chart instead of making a decision.

This protocol operationalizes Cole Nussbaumer Knaflic's **6-Step Data Storytelling Process** grounded in Anne Treisman's preattentive feature processing, Cleveland & McGill's perceptual accuracy hierarchy, and Gestalt visual grouping—converting noisy tables into crisp, action-forcing narratives that any busy operator grasps in one glance.

## Grounding & Source Attribution

Grounded in **Cole Nussbaumer Knaflic**, *Storytelling with Data: A Data Visualization Guide for Business Professionals* (2015) and the visual-psychophysics laboratory of **NoticingMind Realm 00046 (The Preattentive Signal Bench)**:
- **6-Step Explanatory Data Storytelling Process**: (1) Understand the Context -> (2) Choose an Appropriate Visual Display -> (3) Eliminate Clutter -> (4) Focus Attention Where You Want It -> (5) Think Like a Designer -> (6) Tell a Story.
- **Context & Storyboarding**: Exploratory vs. Explanatory separation; **Who / What / How** intake; **3-Minute Story**; **Big Idea** single-sentence formula (1. Unique Point of View + 2. What's at Stake + 3. Complete Sentence).
- **Perceptual Encoding Accuracy** (Cleveland & McGill, 1984): Position along a common scale and bar length outperform angle, area, volume, and color saturation—explaining why direct-labeled bars, lines, and slopegraphs crush pie/donut/3D charts.
- **Gestalt Principles of Visual Perception & Clutter Guillotine**: Proximity, Similarity, Enclosure, Closure, Continuity, Connection—stripping non-data ink systematically until signal dominates.
- **Preattentive Visual Attributes** (Treisman): Strategic Grayscale Mute for background context + **one** high-contrast focal color, weight, size, or enclosure frame to route gaze in ~250ms.
- **Epistemic Boundary**: Grounded in replicated human visual psychophysics (Treisman preattentive features; Cleveland & McGill encoding accuracy) and applied communication craft. Clarity must never cross into cherry-picking or truncated-axis distortion (bar charts MUST start at a zero baseline!).

See [templates/data-story-declutter-checklist.md](templates/data-story-declutter-checklist.md) for the 6-detent Clutter Guillotine and chart-selection matrix.

## Diagnostic Intake Questions

1. **WHO is the specific decision-maker, and what do they already care about or fear?** (Never design for `"general stakeholders"`.)
2. **WHAT exact decision, approval, or action do you need them to take after seeing this data?**
3. **HOW will this be consumed?** (`Live presented slide` vs. `Standalone emailed slideument/memo`—live slides stay sparse; standalone memos carry concise direct annotations.)
4. **What is the raw dataset, metric series, or existing messy chart we are transforming?**
5. **What is the single tension or inflection point in the data?** (e.g., where cost diverged from revenue, where churn spiked, where one cohort outperformed.)

## Step-by-Step Operational Protocol

### Step 1: Lock Context, 3-Minute Story & Big Idea (Before Opening Chart Tools)
1. **Separate Exploratory from Explanatory:** Discard the 90% of exploratory cuts that did not move the decision; keep only the evidence directly proving the recommendation.
2. **Draft the Big Idea (1 Complete Sentence):** Must include all 3 elements:
   - *Point of View* + *Stakes* + *Complete Sentence*.
   - *Weak:* `"Q3 Churn Analysis"`
   - *Strong Big Idea:* `"Onboarding delays past Day 14 drove 68% of Q3 SMB churn ($210k ARR lost); adding a 48-hour kickoff gate protects $150k+ next quarter."`
3. **Outline the 3-Minute Storyboard (3–5 Low-Tech Frames):** Setup/Context -> Rising Tension/Complication -> Inflection Evidence -> Concrete Call to Action.

### Step 2: Choose the Highest-Accuracy Visual Encoding (Cleveland–McGill Rule)
Select strictly the simplest display matching the analytical job:
- **1 or 2 Headline Numbers:** Big **Simple Text** KPI callout with a crisp comparison phrase (`"38% of renewals stalled"`—do not force a chart for 2 numbers!).
- **Exact Lookup Across Multiple Units:** Clean **Table** with light borders (or **Heatmap** with muted color ramp for quick pattern scanning).
- **Comparing Categories:** **Horizontal Bar** (best when category labels are long) or **Vertical Bar**—**ZERO baseline mandatory!**
- **Change Over Time:** **Line Graph** (continuous intervals) or **Slopegraph** (clean 2-point Before vs. After comparison across items).
- **Relationship Between Two Numeric Variables:** **Scatterplot** (with average/quadrant reference line).
- **Explicitly Ban:** 3D charts (distort perception), pie/donut charts with >2 slices, spaghetti charts (>4 undifferentiated lines), and misleading dual y-axes (use stacked small-multiples sharing one x-axis instead).

### Step 3: Run the 6-Detent Clutter Guillotine (Gestalt Declutter)
Strip non-data ink in strict order, verifying visual cognitive load drops at every step:
1. **Detent 1 — Kill Borders & Heavy Boxes:** Remove chart outer frame and boxed legend borders (use Gestalt *Proximity* and whitespace instead).
2. **Detent 2 — Remove or Whisper Gridlines:** Delete vertical/horizontal gridlines entirely—or mute to ultra-faint light gray if exact reading requires them.
3. **Detent 3 — Strip Redundant Data Markers & Noise Decimals:** Drop circular dots on dense lines, round `$142,819.42` to `$143K` unless accounting precision is required, and strip repetitive `%` / `$` symbols into axis subtitles.
4. **Detent 4 — Straighten Axes & Kill Diagonal Text:** Never rotate x-axis labels 45° (switch to horizontal bar chart or abbreviate cleanly: `Jan`, `Feb`, `Mar`).
5. **Detent 5 — Direct-Label Series (Kill Eye-Ping-Pong Legends):** Place series names right next to the final point of each line or inside/beside focal bars so the eye never bounces back and forth to a separate legend box.
6. **Detent 6 — Left-Align Text & Clean Z-Order Alignment:** Align title, subtitle, axis, and takeaway annotation along crisp vertical/horizontal visual lines (never centered-text clutter).

### Step 4: Route Gaze in 250ms With Preattentive Attributes
1. **Push Everything to Gray First:** Turn **all** bars, lines, axes, and context labels to calm muted gray (`#8C9196` / `#B0B5BA`).
2. **Apply ONE High-Contrast Focal Accent:** Highlight ONLY the single decision-critical series, outlier bar, or post-inflection segment in one bold color (e.g., deep cobalt or vermilion), keeping red/green colorblind-safe pairings (blue + orange/vermilion is universally safer!).
3. **Add One Crisp Callout Annotation:** Pin a 1–2 line plain-English explanation right at the inflection point (`"May: Tier-2 lead departed -> backlog +42%"`) and match the focal color to the exact key phrase in your **Action Title**.

### Step 5: Assemble the Executive Narrative Arc (Setup -> Tension -> Resolution)
Wrap the decluttered visual(s) in a crisp 3-act executive briefing:
- **Act 1 — Setup (Shared Baseline):** Where things stood and what goal we agreed to hit.
- **Act 2 — Conflict / Inflection (Visual Proof):** What broke, shifted, or surprised us—proved by 1–2 decluttered charts with action titles.
- **Act 3 — Resolution (Specific Ask):** Exact decision, budget/owner, and expected measurable outcome.

## Structured Output Template

````markdown
# Executive Data Story Blueprint: <Topic / Decision>

## 1. Context & Big Idea
- **Decision-Maker (Who):** `<Exact person / group>`
- **Required Action (What):** `<Exact approval or shift>`
- **Delivery Format (How):** `<Live deck | Standalone executive memo>`
- **Big Idea (1 Complete Sentence):** `<POV + Stakes + Complete Sentence>`

## 2. Visual Specification & Chart Redesign
- **Recommended Chart Type:** `<e.g., Direct-Labeled Line / Horizontal Bar / Slopegraph / Simple Text>` *(Why: Cleveland-McGill encoding fit)*
- **Action Title (Replaces Passive Label):** `<7–12 word takeaway headline matching focal color>`
- **Axis Integrity Check:** `<Bar chart starts at 0? Units simplified? Zero dual-axis traps?>`

### 6-Detent Clutter Guillotine Diff
| Detent | Clutter Removed | Clean Replacement |
| :---: | :--- | :--- |
| `1` | `<Chart border / legend box>` | `<Whitespace + Gestalt proximity>` |
| `2` | `<Dark gridlines>` | `<Removed / subtle gray>` |
| `3` | `<Extra decimals / markers>` | `<Rounded units / clean line>` |
| `4` | `<Diagonal rotated labels>` | `<Horizontal bars / concise ticks>` |
| `5` | `<Detached color legend>` | `<Direct inline series labels>` |
| `6` | `<Unclear visual hierarchy>` | `<Muted gray context + 1 focal accent>` |

### Preattentive Visual Encoding Plan
- **Muted Context (`Gray`):** `<All baseline/comparison series>`
- **Single Focal Signal (`Cobalt / Vermilion`):** `<Exact bar, line segment, or inflection zone>`
- **Inline Inflection Callout:** `<1-line annotation placed directly beside the data event>`

## 3. 3-Act Narrative Script (3-Minute Story)
1. **Setup (Context):** `<2–3 sentences>`
2. **Tension / Inflection (Proof):** `<2–3 sentences walking the eye straight to the highlighted visual>`
3. **Resolution (Decision & Ask):** `<Specific ask, owner, and timeline>`
````

## SMB Problem-Solving Applications

- **Client QBR Rescue for a Digital Agency**: Strips a 28-slide rainbow Google Analytics dump down to 4 clean visuals anchored on one Big Idea (`"Organic Demo Requests Up 34% Despite Paid CPC Surge; Shift $4k/mo to Bottom-Funnel Landing Pages"`), renewing an at-risk annual retainer on the spot.
- **Owner Securing a Bank Line or Hiring Budget**: Replaces a dense 12-tab P&L spreadsheet with a slopegraph + direct-labeled capacity vs. demand line chart showing the exact month technician backlog crossed overtime cost—winning instant approval.
- **Ops Weekly Standup Dashboard**: Converts an ignored 14-metric BI screen into 2 simple-text KPIs + 1 grayscale-muted trend line highlighting only the active SLA breach cohort in vermilion.

## Quality Rubric & Anti-Patterns

**Pass Criteria:**
- [ ] Opens with a complete 1-sentence **Big Idea** containing POV + Stakes + Action.
- [ ] Chart type follows Cleveland–McGill accuracy (zero 3D effects, zero >2-slice pies, zero truncated bar baselines).
- [ ] All 6 Clutter Guillotine detents are applied and series are directly labeled (zero legend eye-ping-pong).
- [ ] Uses **grayscale context + ONE focal color** (colorblind-safe) paired with a crisp Action Title instead of a passive topic label.
- [ ] Explicitly separates exploratory data work from the explanatory executive narrative.

**Anti-Patterns to Reject:**
- **Passive Topic Titles**: Titling a slide `"Monthly Revenue"` instead of stating the takeaway.
- **Rainbow Spaghetti Charts**: Assigning 7 saturated colors to 7 lines so nothing stands out preattentively.
- **Truncated Bar Chart Y-Axes**: Starting a bar chart at 80% to artificially exaggerate a 4% swing (violates data integrity—use a line chart or slopegraph if zooming into subtle rate changes, clearly labeled!).
- **Dual Y-Axis Manipulation**: Plotting two unrelated scales on opposite sides of the same frame to imply fake correlation.
