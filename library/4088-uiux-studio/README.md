# uiux-studio

A [Claude Code](https://claude.com/claude-code) skill for question-first UI/UX and motion design.
Before it designs anything, it interviews you in rounds (purpose, audience, platform, languages
and RTL, currency, animation, 3D, brand, content and tech), then designs from the agreed brief.

When the product already exists, it scans the project first (home, login, signup, store,
product, cart and checkout pages, tokens, components, motion) and extends that design instead of
starting over.

Grounded in Val Head's *Animation in Design Systems*, Erik Spiekermann's *Stop Stealing Sheep*,
Tim Brown's *Combining Typefaces*, Donna Spencer's *A Practical Guide to Information
Architecture*, Frank Chimero's *The Shape of Design*, Zajno's motion principles and Built for
Mars' UX psychology glossary.

## Install

```bash
git clone https://github.com/IbrahimMohamedAbouHalima/uiux-studio ~/.claude/skills/uiux-studio
```

Restart Claude Code. The skill triggers on design requests ("make me a site for my bakery",
"add a checkout page to my shop"), or run it directly with `/uiux-studio`.

The books are not included. Put your own PDFs in `G:\Books\UIUX`, or set `UIUX_BOOKS_DIR` to
their folder. Searching them needs `pdftotext` (bundled with Git for Windows; `poppler-utils`
elsewhere) or `pip install pypdf`.

## What's inside

- `SKILL.md`: the interview-then-design workflow, with the existing-project mode
- `scripts/scan_ui.py`: maps an existing codebase's pages by role and its design language
- `scripts/book_search.py`: searches the reference PDFs with page numbers
- `references/`: existing-project playbook, book index, discovery questions, information
  architecture, motion, typography, UX psychology, inspiration and sources
