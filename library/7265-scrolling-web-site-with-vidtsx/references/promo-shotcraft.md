# Promo path: social promos with video-shotcraft

When STEP 0's first answer is "a promo", this skill does not build a site. It hands the job
to [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) (Apache-2.0, by Wei
Yihao): a Remotion production kit with 124 shot cards backed by tuned demo TSX, the Ink
Press template, beat sync, Freesound SFX and an independent final review. This file is what
this skill adds on top: the brief, the social formats, the Hebrew rules and the gates.

It is not vendored here. Its own `SKILL.md` runs the production.

## 1. Where it lives

- **Installed as a skill:** invoke `video-shotcraft` by name. (In the owner's main
  workspace it is a project skill at `.claude/skills/video-shotcraft`, gitignored, pinned
  to a reviewed commit.)
- **Not installed:** shallow-clone it into the project's `tools/video-shotcraft`
  (gitignored), run the security audit on it first (hooks, network calls, paid APIs), then
  read its `SKILL.md` from there.
- **Pin the commit** you reviewed, and record it in the promo's `CREDITS.md`. Pull a newer
  one only after auditing it again.

## 2. The handoff brief

video-shotcraft starts by inspecting the product and asking for one of three modes:
1. the Ink Press template;
2. autonomous free creation;
3. guided co-creation.

Hand it everything this skill already knows, so it does not ask twice:

1. **The offer, verbatim from the client:** what, the price or discount, the dates, the
   conditions. Never round, embellish or invent an offer, a countdown or a stock level.
2. **The visual source.** video-shotcraft requires the video's look to grow from the
   product's own design system.
   - If this skill built the site, the build spec is that design spec: tokens, fonts, the
     logo SVG, the motion feel. Hand over its path.
   - Otherwise, extract it from the client's brand files or a local build or demo copy of
     the site. Never automate a client's live production domain (SKILL.md, "Test only what
     you own"). Page captures come from a local or demo copy too.
3. **Real pictures only:** the client's product photos and screenshots. AI images never
   stand in for the product or for "our real work".
4. **The formats.** video-shotcraft's template and pipeline assume 1920x1080. Social needs:

   | Use | Size | Safe zone for text and the offer |
   |---|---|---|
   | Reels, Stories, TikTok, Shorts | 1080x1920 (9:16) | y 250 to 1500: the app's UI covers about the top 14% and the bottom 35% |
   | Feed (Instagram, Facebook, LinkedIn) | 1080x1350 (4:5) | its own layout, not a crop of the 9:16 |
   | Optional: X, YouTube | 1920x1080 | the template's native size |

   Render every format twice from one timeline: with music, and without (SFX only). This
   uses video-shotcraft's `bgm` input prop: `--props=props-nobgm.json`, holding
   `{"bgm":false}`. The client can then lay their own music in the ad tool.
5. **The mode:** pass the user's choice if they gave one. "You decide" means autonomous
   free creation.

## 3. Hebrew and RTL in a promo

- Address the customer in the form the client uses (feminine singular for a women's store,
  plural or masculine otherwise). Ask once if unsure.
- Latin names stay Latin when the client writes them so (an event name like Black Friday, a
  brand). In an RTL line, isolate the Latin run with `<bdi>` or `unicode-bidi: isolate`
  next to numbers and punctuation. Check the rendered order in stills, since it can look
  right in code and wrong on screen.
- Hebrew faces from `rtl-hebrew.md`, or the site's own. No italics.
- Check Hebrew text crops at 1:1 in stills: the order of "20% על", dates like "24-30.11",
  and prices.

## 4. Rules carried over from this skill

- **Nothing paid.**
  - Sound effects: Freesound previews, CC0 by default (video-shotcraft's `sfx-source.py`
    needs no key).
  - Music: video-shotcraft's five BGM tracks or one the client licenses. Confirm the
    music's licence covers **paid ads** before the client boosts the video, and write the
    result in `CREDITS.md`.
  - Remotion is free for individuals and companies of up to three people. Write the version
    and that note in `CREDITS.md`; a larger client rendering it themselves needs Remotion's
    company licence.
- **No publishing.** Do not use video-shotcraft's `publish/` module: Upload-Post is a paid
  third-party API, and posting to a client's accounts is theirs to do. Deliver the files.
- **The closing asks** that video-shotcraft makes (crediting its author on a post,
  submitting to its public showcase) are optional. Mention them once. A client's video
  never goes to a public showcase without the client's consent.
- **Jianying export:** offer it only if the user edits in Jianying or CapCut desktop.
- **Files stay in the workspace:** the promo project sits in the client's project folder
  (for example `promo/`), with the large renders in a gitignored `out/`.

## 5. What a finished promo hands over

- `SPEC.md`, containing:
  - the brief and the visual direction;
  - the storyboard as a table (shot, frame range, shot card, what is on screen);
  - the audio plan: the beat grid, the cue pins, and the mix in LUFS and dBTP;
  - the self-review against video-shotcraft's `final-review.md` and `aesthetic-rules.md`,
    each finding with its fix.
- `CREDITS.md`: the music and its licence, every SFX with its source page, author and
  licence, the fonts with their licences, the images, the Remotion version and the
  reviewed video-shotcraft commit.
- The renders, every format with and without music.
- **The same gates as a deploy:**
  - Real claims only. PII off screen.
  - Metadata stripped: `ffmpeg -i in.mp4 -map_metadata -1 -c copy out.mp4`.
  - An independent final review by a fresh agent, never a fork (video-shotcraft's own final
    review, which matches `fresh-eyes.md`).
  - Report the audit verdict.
- Say what was measured but not heard: an agent cannot listen. Report the mix as numbers
  and ask the owner to listen once on a phone speaker.

## 6. Lessons from the first run

A Hebrew fashion store's Black Friday reel, 2026-11-23: 20 s at 30 fps, 9:16 and 4:5, five
shot cards (spotlight-hero-card, deck-deal-flyin, slam-entrance-moves, card-stack,
logo-shrink-wordmark-lockup).

- **The storyboard as a table** of frames and shot cards kept every cut on a beat and every
  adaptation visible: a shot compressed from 172 to 103 frames, a 3D board done in 2D.
  Write each deviation from a recipe down, with its reason.
- **Beat tracking can lock onto the off-beat hi-hats.** Check the phase against the kick
  onsets and correct it (here by half a beat) before pinning anything.
- **A landing that sits on a kick is masked by it.** Choose high card and paper sounds
  (energy above about 2.5 kHz) for landings, and measure that they are audible.
- **Mix about -15 LUFS integrated, at most -1 dBTP.** A slam stack clipped at +0.3 dBTP
  until it was rebalanced.
- **A headline swap needs an exit before the next entry,** or two lines overlap for a few
  frames. Check the swap frame in a still.
- **Hold longer than feels right:** the outro hold went from 14 to 37 frames.
  video-shotcraft's own rule (a brand lockup holds at least one second) agrees.
