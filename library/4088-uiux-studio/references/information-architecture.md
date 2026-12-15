# Information architecture and navigation

Source: Donna Spencer, *A Practical Guide to Information Architecture* (UX Mastery), referred
to here as **Spencer**. The mobile notes in section 6 are general practice.

IA has three parts: **organise** the content or objects, **describe** them clearly (labels),
and give people **ways to get to them** (navigation and search). Do the structure before the
visuals; a beautiful screen on a bad structure still fails.

## Contents
1. How people look for information
2. How people think about categories
3. Classification schemes
4. IA patterns
5. Labels
6. Navigation
7. Process and testing

---

## 1. How people look for information

Spencer calls the idea that people only search, or only browse, a myth. Everyone does both;
**the task decides.** Design for the behaviours your users actually have (Round 5 of the
interview asks this).

| Behaviour | What it looks like | Design response |
| --- | --- | --- |
| Finding a known item | They know what they want, have words for it, and will recognise the answer | Search, an A-Z index, clear direct links |
| Exploring | A vague need, maybe no vocabulary for it; the need changes as they learn | Cross-links between related content, rich overview pages; search helps little |
| Refining and narrowing | Many options, some criteria in mind (a gift for a 5-year-old who likes trucks) | Filters that update live as criteria change; faceted browse that never offers a zero result |
| Comparing | Weighing a shortlist | Side-by-side comparison, consistent attributes |
| Getting a broad idea | Wants the gist before committing | Summaries and overviews up front |
| Diving into detail | Wants depth on one item | Full detail pages, specs, documents |
| Discovering unknown things | Doesn't know what exists | Recommendations, "related", curated collections |
| Keeping up to date | Returns for what is new | Feeds, "new" sections, notifications, email |
| Re-finding | Coming back to something seen before | History, favourites/wishlist, "recently viewed", stable URLs |

Bad filters make people set every criterion up front and then return nothing, with no clue
which criterion caused it. Good filters respond as you change them.

## 2. How people think about categories

- Categories exist in people's heads, formed by experience, so they differ between people,
  communities and cultures. Few are universal.
- **There is no "right" set of categories** for a body of content. The best one depends on what
  people already know, what they use the information for and how they think. The
  organisation chart is rarely it.
- Category boundaries are fuzzy, and some members are better examples than others. Expect
  overlap, and design for items that belong in two places.

## 3. Classification schemes

**Exact schemes** have obvious homes for each item: **alphabetical, time (chronological),
geography, format**. They are easy to build, and best when users know exactly what they are
looking for (A-Z directories, archives by date, store locators).

**Ambiguous schemes** must be designed and require judgement calls: **topic/subject,
audience, task**, and similar. They are better for exploring and learning, but the fuzzy
boundaries need testing.

Cautions:
- **Audience-based schemes** ("For parents / For teachers / For students") overlap badly:
  where does a fun activity for kids go? Use audience splits only when the audiences truly need
  different content and can tell which one they are.
- Organising by **internal department** reflects how the company thinks, not how users do.
- Combining schemes is normal: topic at the top, filtered by format, sorted by date.
- Changing a scheme scares owners more than users. Occasional visitors rarely remember paths,
  so a better structure usually beats a familiar one.

## 4. IA patterns

Spencer's simple patterns. Most sites are one, or a combination.

| Pattern | Shape | Good for |
| --- | --- | --- |
| Hierarchy | Tree of categories; wide and shallow beats narrow and deep | Most content sites, company sites |
| Database | Many items of one kind with attributes, reached by search and filters | Catalogues, recipes, listings, products |
| Hypertext | Pages linked by relationships, not a tree | Wikis, knowledge bases, exploration |
| Linear | A fixed sequence | Checkout, onboarding, wizards, courses |

Combined patterns: a hierarchy over a database (shop categories leading to filtered
products), subsites with their own local navigation, or a hub and spoke (a home or dashboard
that tasks start from and return to, common on mobile).

## 5. Labels

- **The best labels are dull, boring and completely obvious.** Be innovative with content
  and features, not with labels.
- Call things by their **correct name, in terms the audience knows**. If correct and familiar
  terms diverge, use the correct term and add a short description or a second route.
- **Be consistent.** Things that look the same are assumed to be the same: don't write
  "Contact us" in one place and "Get in touch" in another, and label two links to the same page
  the same way.
- Use the conventions people learned elsewhere: Contact us, About us, Cart, Account.
- Translate labels with the space they will need. Long compound words (German, Finnish) break
  horizontal navigation; Arabic and English differ in length too.

## 6. Navigation

**Spencer's navigation components and when to use them:**

| Component | Use when |
| --- | --- |
| Horizontal bar | Few top-level items with short labels, unlikely to grow, no long translated words; leaves width for content; shows 1-2 levels |
| Vertical bar (side) | Many or changing top-level items, long labels, translations; good for hierarchies a few levels deep (indent sub-levels clearly) |
| Inverted L | A global horizontal bar plus section-specific vertical navigation; large sites and subsites |
| Tabs | A horizontal bar that always has a second level; visually connect tab to sub-level |
| Drop-down / fly-out | Preview the next level without a click; helps people understand categories |
| Breadcrumbs | Deep hierarchies; shows where you are |
| Site map, big footer | Secondary routes and orientation on large sites |
| A-Z index | Known-item lookup |
| Link-rich home page | Sites with many destinations and frequent visitors |
| Filters, faceted browse | Database-pattern content |

Right-to-left: side navigation usually moves to the right, and the whole order mirrors.

**Mobile (general practice):** a bottom tab bar of 3-5 top destinations beats a hamburger for
discovery, because a hidden menu is forgotten. Keep primary actions within thumb reach. Use a
hamburger or "More" only for secondary destinations. Follow platform back behaviour: the
Android back gesture and the iOS edge swipe.

**Design order (Spencer):**
1. **Start with the content page**, not the home page. It is where people spend their time,
   where they succeed or fail, and often where search engines land them, which makes it the
   real home page for many visitors. Decide what must be on it, where people want to go next
   (deeper, sideways, related) and where you want them to go next (related or upsold items).
2. Then design the pages that link into content pages (category lists, search results).
3. Then the home page.
4. Revise, and get help: show people.

## 7. Process and testing

1. **Understand the context:** goals, constraints, scenarios and pain points.
2. **Research people:** what they need to do and how they look for information.
3. **Inventory and audit content:** what exists, what is needed, and what can go.
4. **Draft** the IA (use card sorting to generate ideas from users' own groupings).
5. **Tree test** the draft before any visuals: give people realistic scenarios ("Where would you
   find X?") on a text-only hierarchy and watch where they go. Fix labels and groupings, then
   retest.
6. **Communicate** it with a conceptual sitemap (big picture) and a detailed sitemap (every
   page), then wireframes for the navigation.
7. **Test the navigation** in context once it is designed.

For the user's deliverable: present the sitemap as an indented list or a Mermaid diagram, mark
the primary navigation, the pattern chosen and why, and the 3-5 key journeys it supports.
