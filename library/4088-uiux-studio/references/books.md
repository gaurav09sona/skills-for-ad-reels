# The reference books

The skill's principles come from five books kept as PDFs in **`G:\Books\UIUX`** (set the
`UIUX_BOOKS_DIR` environment variable if they move). The other reference files are distilled
notes from these books. Go to the books themselves when a notes file does not answer the question,
when a judgment call needs a citation the user can check, or when the user asks "why".

## Searching them

`scripts/book_search.py` extracts the text once (pdftotext, or pypdf as a fallback), caches it
per page under `~/.cache/uiux-studio/books`, and searches it:

```bash
python scripts/book_search.py list                                     # books, aliases, page counts
python scripts/book_search.py search "content inventory" --book spencer
python scripts/book_search.py search "exit entrance" --book head
python scripts/book_search.py search "reversed type" --any --max 5
python scripts/book_search.py page spencer 180 182                     # read pages (max 5 at a time)
```

Aliases: `head`, `spiekermann` (or `sheep`), `brown`, `spencer` (or `ia`), `chimero`. Any other
PDF added to the folder becomes searchable under an alias made from its file name.

Search is plain word matching: by default every word must appear on the page. Use 2-3
distinctive words, add `--book` to narrow, and use `--any` for synonyms. Then read the best
one to three pages with `page` before relying on a passage. A snippet alone can mislead.

**Chimero's PDF drops the fi/fl/ff ligatures** ("di erent", "bene t"), so search for
ligature-free stems: `erent`, `purpose`, `context`. Spiekermann's PDF pages are two-page
spreads, so one PDF page holds two printed pages.

## Citing and quoting

- Cite as *Author, PDF p. N* (for example "Spencer, PDF p. 180"). PDF page numbers differ from
  the printed folios, and the PDF number is the one the user can open.
- Paraphrase. Quote at most a short sentence when the exact wording matters. Spiekermann's PDF
  is licensed CC BY-ND 4.0 and Chimero's CC BY-NC-SA 3.0; Head, Brown and Spencer are all
  rights reserved. None of them should be copied into deliverables at length.
- Put citations next to the decision they support ("ease-out for the drawer's entrance (Head,
  PDF p. 22)"), not in a bibliography at the end.

## What is where (PDF pages)

### Val Head, *Animation in Design Systems* (Adobe, 2019): alias `head`, 39 pp.
| Topic | Pages |
| --- | --- |
| Why a design system needs a stance on motion | 3-4 |
| Scoping guidelines: talk to the people who will use them; reference other systems | 5-7 |
| **Motion audit of an existing product** (collect, describe, group, consolidate) | 8-10 |
| Motion principles: sources, three brand attributes, tests for a good principle | 11-16 |
| Building blocks: duration, animated properties, easing, custom curves, tokens | 17-29 |
| Choreography (entrances inform exits, sequencing, stagger, motion paths), named effects | 30-38 |

### Erik Spiekermann, *Stop Stealing Sheep & Find Out How Type Works* (4th ed., 2022): alias `spiekermann`, 127 pp.
| Chapter | Pages |
| --- | --- |
| 1 Type is everywhere | 7-15 |
| 2 What is type? | 16-21 |
| 3 Looking at type | 22-32 |
| 4 Type with a purpose (matching faces to jobs) | 33-41 |
| 5 Type builds character (tone, feeling, corporate type) | 42-53 |
| 6 Types of type (families, mixing) | 54-69 |
| 7 **How it works**: letter, word and line spacing, line length, reading distance | 70-79 |
| 8 Putting it to work: placement and page layout | 80-88 |
| 9 Type on screen | 89-92 |
| 10 Variable fonts | 93-96 |
| 11 There is no bad type | 97-108 |

### Tim Brown, *Combining Typefaces* (Five Simple Steps, 2013): alias `brown`, 63 pp.
| Chapter | Pages |
| --- | --- |
| Why combine typefaces | 5-7 |
| 1 Type: designers, anatomy, families, classification, jobs | 9-17 |
| 2 Context: chunks of a composition and the jobs they do | 19-23 |
| 3 Choosing typefaces: goals, anchor face, absorbing text and type, tech check | 25-35 |
| 4 Judging combinations: texture, rhythm, proportion, shape; evaluating | 37-48 |
| 5 Critique of real combinations | 51-61 |

### Donna Spencer, *A Practical Guide to Information Architecture*: alias `spencer`, 443 pp.
| Chapter | Pages |
| --- | --- |
| 1 What is IA / 2 IA in a project (redesign vs new) / 3 Who does IA | 17-53 |
| 5 Before you start: context, goals, constraints | 63-85 |
| 6-8 Learning about users, analysing and communicating research | 86-144 |
| 9 How people look for information | 145-166 |
| 10 How people think about categories | 167-177 |
| 11 **Content you have**: full/partial inventory, content audit, what to collect | 178-190 |
| 12 Content you need / 13 Communicating about content | 191-203 |
| 14 Content planning and priorities | 204-220 |
| 15 Classification schemes | 221-254 |
| 16 IA patterns | 255-300 |
| 17 Labels and language | 301-312 |
| 18 How to create an IA / 19 Testing IA (card sorts, tree tests) | 313-352 |
| 20 Communicating IA: sitemaps, wireframes | 353-366 |
| 21 Navigation core / 22 Navigation extras (breadcrumbs, big footers, A-Z) | 367-403 |
| 23 Designing navigation (start with the content page) | 404-420 |

### Frank Chimero, *The Shape of Design* (2012): alias `chimero`, 121 pp.
| Chapter | Pages |
| --- | --- |
| Introduction | 9-11 |
| 1 How and Why | 14-22 |
| 2 Craft and Beauty | 24-29 |
| 3 Improvisation and Limitations | 31-39 |
| 4 Form and Magic (message, tone, format: the three levers) | 41-51 |
| 5 Fiction and Bridges | 54-61 |
| 6 **Context and Response** (observe the space before you design for it) | 63-69 |
| 7 Stories and Voids | 72-80 |
| 8 Frameworks and Etiquette | 82-90 |
| 9 Delight and Accommodation | 92-98 |
| 10 Gifts and Giving | 100-113 |

## Which book for which question

| Question | Go to |
| --- | --- |
| What should this animation do, and how should it feel? | Head 11-16, 17-29 |
| The existing product's motion is a mess; how do I consolidate it? | Head 8-10 (motion audit) |
| Which typeface fits this job and brand voice? | Spiekermann 33-53; Brown 25-35 |
| Do these two faces work together? | Brown 37-48 (and 51-61 for worked examples) |
| Line length, line height, tracking, reversed type | Spiekermann 70-79 |
| Type on screens, variable fonts | Spiekermann 89-96 |
| How do people look for things on this site? | Spencer 145-166 |
| Categories, menus, labels | Spencer 167-177, 221-254, 301-312 |
| What is on the existing site, and what should stay? | Spencer 178-190 (content inventory) |
| Navigation components and the order to design pages in | Spencer 367-420 |
| What is this design for? Ground the brief | Chimero 14-22 |
| Working with what exists: respond to the context | Chimero 63-69 |
| Designing for contribution (reviews, UGC, communities) | Chimero 82-90 |
| Delight without getting in the way | Chimero 92-98 |

Two web sources sit beside the books and are summarised in `motion.md` (Zajno,
motion.zajno.com) and `ux-psychology.md` (Built for Mars, builtformars.com/ux-glossary).
