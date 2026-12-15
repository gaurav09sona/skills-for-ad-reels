# Copy, pages and sections

Read this when writing the copy (interview round 1 answered "write it for me" or "fill the gaps") and when deciding which pages and sections the site needs.

Contents: [What you need first](#what-you-need-first) · [Voice](#voice) · [Headlines](#headlines) · [Section by section](#section-by-section) · [Pages](#pages) · [Search basics](#search-basics) · [Editing checklist](#editing-checklist)

## What you need first

You cannot write honest copy without these five. Ask only for what is missing.

1. **The offer:** what they sell, in the words a customer would use.
2. **The buyer:** who it is for, and what they are doing or worrying about when they arrive.
3. **The action:** the one thing the site should get them to do.
4. **The proof:** real numbers, named clients, testimonials, years, credentials. Whatever is true.
5. **The difference:** why this one and not the alternative (including doing nothing).

If they have an old site, a deck, a sales call transcript or reviews, read those first: the best lines are usually something a customer already said.

**Never invent proof.** No made-up statistics, testimonials, client names, awards or prices. Where a fact is missing, write a specific placeholder in square brackets that says exactly what belongs there: `[Result for a named client: metric, change, timeframe]`. The build prints every placeholder left on the site, and you list them in the hand-over.

## Voice

The voice that worked on both original sites, and across the three reference sites:

- **Plain words.** Write the way the buyer talks. If a term needs explaining, use the explanation instead.
- **Specific over impressive.** "Replies within one working day" beats "lightning-fast support". A number, a name or a timeframe in most sections.
- **Say it once.** One idea per section. If two sections make the same point, cut one.
- **Short.** Headlines under 10 words. Sub-headlines under 25. Body paragraphs two or three sentences. Card text one or two.
- **About them.** "You" more than "we". Lead with what they get, then how.
- **No hype.** Cut "revolutionary", "seamless", "cutting-edge", "unlock", "supercharge", "world-class", "solutions". Cut exclamation marks.
- **Honest limits build trust.** A line like "Free. No pitch." or "Not for teams under five" persuades more than another superlative.
- Sentence case for headings. No full stop on a headline unless it is two sentences. Match the person's spelling (UK or US) from their own writing.

## Headlines

The hero headline says the outcome and hints at who it is for. Patterns that work, with made-up examples:

| Pattern | Example |
|---|---|
| Outcome + how | Fill your calendar from the searches you already rank for |
| Category + benefit | Payroll software that runs itself |
| The advantage, stated flat | The unfair advantage for independent clinics |
| A place where a good thing happens | The workspace where proposals write themselves |
| The question the buyer is asking, answered | Ready to be the first name they find? |
| Old way, crossed out | Stop paying for five tools that do one job |

Section headings are claims, not labels. "How it works" is a label; "Live in ten minutes" is a claim. Verb-first claims read well down a page (Build…, Launch…, Replace…, Unify…), and a label can still sit above as a small eyebrow. Two short sentences can carry a turn: "Don't take our word for it. Take theirs."

Sub-headline: who it is for, what it does, why it is different, in two lines.

Buttons: a verb and the thing they get ("Get my free audit", "See pricing", "Book a 20-minute call"). The same primary action, in the same words, everywhere on the site. If customers ring rather than fill in forms (trades, clinics, restaurants), the primary button is a click-to-call link showing the number, with the form as the second option. Under the main button, one line that removes a worry ("No card needed", "Reply within a day").

## Section by section

A homepage is an argument in order. Each section answers the question the previous one raised. Choose the sections this business needs; most sites use seven to ten of these.

| # | Section | The visitor is asking | What goes in it | Natural animations |
|---|---|---|---|---|
| 1 | Hero | What is this, and is it for me? | Eyebrow proof, headline, sub-headline, one main button, a visual that shows the product | I5, A5, A6, A7, S4, S11, S13 |
| 2 | Logos | Who else trusts this? | 6 to 12 real client or press logos, a short label | A1 |
| 3 | Problem | Do you understand my situation? | One paragraph in their words: what changed, what it costs them | S3, S8 |
| 4 | What you get | What exactly do you do? | 3 to 5 benefits, each with a mock-up or image, a short claim and one line | S1, A5, A9, I1, S7 |
| 5 | How it works | What happens after I say yes? | 3 to 5 steps with timing ("Week 1"), what they do and what you do | S5, A4, S10 |
| 6 | Proof | Does it actually work? | Stats with sources, case study cards with a real result in the title | S9, S6 |
| 7 | Voices | What do people like me say? | Real quotes with name, role and company | A2 |
| 8 | Comparison | Why not the alternative? | A plain table: you against the usual options, honest about trade-offs | S1 |
| 9 | Pricing | What does it cost? | 2 or 3 plans, who each is for, what is included, the action | S1 |
| 10 | About or founder note | Who is behind this? | A photo and a short first-person note | S1 |
| 11 | FAQ | What about my specific worry? | 5 to 8 real objections answered directly, price and timing included | I4 |
| 12 | Final call to action | What do I do now? | The promise restated, the main button, the worry-remover | S2, I3, A7 |

Notes:
- If proof is thin, lead with the product (a strong A5 and S5) and keep the proof section small and true rather than padded.
- The comparison and pricing sections are where vague copy is punished. Be exact.
- FAQ answers start with the answer ("Yes.", "From £900 a month.", "Usually six weeks.") and then explain.
- Every section should make sense to someone who landed on it without reading the one above.

## Pages

Start small; add pages only when there is real content for them.

- **One-page site:** home with anchored sections, plus contact, privacy and terms. Right for launches and single offers.
- **Standard small business or agency:** home, services (one page, or one per service if each can carry 300+ honest words), how it works, case studies or results, pricing, about, contact, privacy, terms, 404.
- **Product:** home, product or features, pricing, customers, about, contact or sign-up, legal, 404. Docs and blog only if they will be maintained.

Inner pages follow a short form of the homepage argument: a page hero (what this page is, for whom), the detail, proof specific to this page, the same call to action. Reuse `src/partials/cta.html` at the foot of every page.

Contact and lead pages: ask only for what is needed to reply (name, email, one open question). Say what happens next and when. Forms work without a backend for review; set `data-endpoint` before launch.

Legal pages: write sensible template text, mark the blanks with placeholders, and say clearly in the hand-over that a legal adviser should review them. Do not present them as legal advice.

## Search basics

- One `h1` per page containing what the page is about in the buyer's words.
- A unique `title` (about 50 to 60 characters, brand last) and `description` (about 150 characters that earn the click) in each page's meta comment.
- Real text in the HTML. Count-ups and typed text keep their final values in the markup, which the toolkit already does.
- Descriptive link text ("See the Waterdrop case study", not "click here"). `alt` text on meaningful images.
- Set the live domain in `site.json` so canonical links, the sitemap and robots.txt are right.

## Editing checklist

Before the copy goes on the page, read it once as the buyer:

- Could a competitor paste this headline on their site unchanged? If yes, make it specific.
- Is there a number, name or timeframe in the hero, the proof and the pricing?
- Does any sentence say nothing if you delete the adjectives? Delete the sentence.
- Is the same action asked for the same way every time?
- Is every fact either supplied by the person or marked as a placeholder?
- Read the headings alone, top to bottom. Do they tell the whole story?
