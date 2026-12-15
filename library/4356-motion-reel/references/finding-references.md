# Finding motion references when the user has none

Never pick a style on your own. Find candidates, show them, and let the user choose.

## Where to look, in order

1. **The brand's own videos on X.** If the reel is about a product, open the product's X profile and its
   **Media** tab (`https://x.com/<handle>/media`). Launch and feature videos there are made by the
   product's own design team and are the best match for its UI.
2. **whatships.com.** A directory of product launch videos, searchable by company and style. Good for
   "something like Linear / Arc / Notion launch films" when the product has no videos of its own.
3. Similar products' X **Media** tabs, if both of the above come up empty.

Use the browser pane to look (X needs the user's sign-in; ask them to sign in there if it asks).

## What to show the user

3-5 candidates, each with the link and one line on the look ("white UI, blue accent, phone close-ups,
springy pops"). Ask which one or two to follow. Do not download, plan or build anything until they answer.

## Once chosen

```bash
bash SKILL_DIR/scripts/ref_sheets.sh PROJECT_DIR URL1 URL2
```

Then read the sheets and write `refs/MOTION.md` (see SKILL.md step 2).
