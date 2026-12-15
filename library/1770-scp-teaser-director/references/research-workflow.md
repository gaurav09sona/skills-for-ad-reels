# Research workflow for an INTRO

Moved verbatim in substance from the pre-2026-11-28 SKILL.md.

Research each SCP before choosing its opening language: read the primary
article and relevant linked context, inspect available article imagery, and
investigate topic-relevant visual, musical or cinematic approaches beyond the
old references where useful. Browse for missing evidence or references;
disclose gaps rather than claim research not performed.

Search for useful secondary explanations, including r/SCPDeclassified, and
incorporate user-supplied links. Give an annotated reading list with source
URLs, roles, usefulness and actual read/access status. Verify important
interpretations against primary passages; community explanations are not canon.

First check `research/SCP-XXXX/inbox/` for copied sources and follow
`research/RESEARCH_SOURCE_WORKFLOW.md`. Ignore empty templates, preserve raw
copies, record provenance, read scope and verification separately.

**Bounded-source exception:** when the user limits the sources (a blind test, a clean-context
rewrite, an explicit ban), do not run retrieval for excluded sources and do not open a forbidden
file just because an allowed file links to it. Note the constraint and continue with the primary.

## 3-step retrieval for every Reddit/community link (see tools/REDDIT_READER.md)

1. Python CLI: `python3 tools/reddit_reader.py <URL> --out-dir research/SCP-XXXX/sources/reddit`.
   Success: file saved automatically. Fail: log the error, go to step 2.
2. Web tool. Success only if the actual post body text is returned and readable.
   A cached summary, a login page or assistant prior knowledge does NOT count.
   If successful, save the retrieved text to `research/SCP-XXXX/sources/reddit/<ID>.md`,
   noting "retrieved via web tool", the date and the exact coverage scope.
   Fail or ambiguous: go to step 3.
3. Manual: tell the user both methods failed and give the exact file path to
   paste into: `research/SCP-XXXX/inbox/XX-<id>.md`, section NOI DUNG GOC.

Do not treat blocked/login HTML as a read. Never omit coverage scope.

## Using secondary sources (added 2026-11-28 after a lapse)

- Read them to understand mechanisms and check facts, then close them before writing.
- Never copy their phrasing, framing devices, jokes, examples, nicknames or the order in
  which they walk through a file. Record their claims in research notes as *claims to
  verify*, not as ready-to-use lines.
- Definitions of classes/terms: verify on the wiki's guide pages (e.g. Anomaly
  Classification System guide, Object Classes), not from a declass.
- After drafting, run `tools/originality/check_overlap.py` and do a by-hand idea check.

## For the INTRO specifically

Also read the episode's own script, brief and `knowledge/episodes/` dossier.
They hold image notes, the body's first line and the payoffs to protect,
which is where the reference intros took their motifs from.
Separate canon, interpretation and invention; never present invented
dialogue as an SCP quotation.
