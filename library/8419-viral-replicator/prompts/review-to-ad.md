# Review-to-Ad — Cluster Reviews into Testimonial Themes

You have `raw-reviews.json` (real or fixture). Cluster the reviews into 2–3 testimonial themes that can each support a 30-second ad spot.

## Step 1 — Cluster

Read every review. Group them by *underlying customer truth*, not feature mention. Two reviews mentioning the same feature are not the same theme if they value it for different reasons.

A theme name should be a customer truth, not a feature name:
- ✅ "I needed someone in my corner."
- ❌ "Customer support."
- ✅ "I wanted to grow without rebuilding my stack."
- ❌ "WordPress integration."

## Step 2 — Cap at 3 themes

If you find more than 3, the top 3 by frequency win. The rest get noted in a "themes we cut" line at the bottom — don't dilute the ad scripts.

## Step 3 — Output format

```
# Testimonial Themes — <brand>

## Theme 1 — "<theme name in customer voice>"

**Customer truth:** 1 sentence — what the customer is actually feeling/needing/escaping.
**Why this theme converts:** 1 sentence — what about this maps cleanly to a viewer's "that's me too" reaction.

**Pull-quote (verbatim):**
> "<exact quote from a review>"
> — <Reviewer name or "Verified User">, <Role>, <Company size>

**Supporting quotes (verbatim):**
> "<quote 2>"
> — <Reviewer 2>
> "<quote 3>"
> — <Reviewer 3>

**Avoid quoting:** any review that praises a feature in vague terms ("works great!"). They don't move people.

---

## Theme 2 — …

(same shape)

---

## Themes we cut

- Theme name — 1-line reason for cutting.
```

## Quote selection rules

- Pull verbatim. Don't smooth grammar. "It just works for me, finally" is more credible than "It works seamlessly."
- One sentence pull-quote, two max. Long quotes don't fit on screen.
- Attribute as fully as the data allows — name + role + company size if available, "Verified User" + role if not.
- Avoid quotes that name competitors unless the customer's competitor switch is the testimonial.

## What this output feeds

The next stage uses each theme's pull-quote as the hook of a 30-second ad. So a theme's pull-quote needs to work as a 0–3s hook line — if it doesn't, swap it for one that does.
